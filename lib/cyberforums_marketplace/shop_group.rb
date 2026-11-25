# frozen_string_literal: true

require "json"
require "net/http"
require "uri"

module ::CyberforumsMarketplace
  # Shop groups (shop-<slug>) mirror approved merchants of the WooCommerce
  # marketplace (MarketKing). The forum is not a place to open shops: groups are
  # created/updated only by the signed WooCommerce webhook (see WooSync).
  module ShopGroup
    VENDOR_REFRESH_OPEN_TIMEOUT = 2
    VENDOR_REFRESH_READ_TIMEOUT = 3

    def self.prefix
      SiteSetting.cyberforums_marketplace_shop_group_prefix.to_s.presence || "shop-"
    end

    def self.shop_group?(group)
      group.present? && !group.automatic && group.name.to_s.start_with?(prefix)
    end

    # True when the group matches the shop prefix AND has at least one marketplace
    # mapping/configuration custom field (so ad-hoc groups named shop-* are ignored).
    def self.configured_shop_group?(group)
      return false unless shop_group?(group)
      cf = group.custom_fields
      VendorFields::TYPES.keys.any? do |key|
        cf.key?(key) && !cf[key].nil? && cf[key].to_s.strip != ""
      end
    end

    def self.shop_groups
      Group
        .where(automatic: false)
        .where("name LIKE ?", "#{Group.sanitize_sql_like(prefix)}%")
        .order(:name)
    end

    # Same settings as the 10-28 pilot group shop-demo-wenpai (admin-changes doc §1).
    def self.preset_attributes
      {
        visibility_level: Group.visibility_levels[:members],
        members_visibility_level: Group.visibility_levels[:members],
        mentionable_level: Group::ALIAS_LEVELS[:mods_and_admins],
        messageable_level: SiteSetting.cyberforums_marketplace_shop_messageable_level.to_i,
        default_notification_level: NotificationLevels.all[:watching],
        public_admission: false,
        public_exit: false,
        allow_membership_requests: false,
      }
    end

    def self.apply_preset!(group)
      group.update!(preset_attributes)
      allow_pm_tags!(group)
      group
    end

    def self.allow_pm_tags!(group)
      ids = SiteSetting.pm_tags_allowed_for_groups.to_s.split("|").map(&:strip).reject(&:empty?)
      return if ids.include?(group.id.to_s)
      SiteSetting.pm_tags_allowed_for_groups = (ids + [group.id.to_s]).join("|")
    end

    # Called from :user_removed_from_group.
    # 1. Scrub stale per-user TopicAllowedUser rows on the shop's PMs so departed
    #    staff cannot keep reading/replying to old customer threads.
    # 2. Best-effort async ping to marketplace-chat BFF to flush vendor staff cache.
    def self.on_user_removed_from_group(user, group)
      return 0 unless SiteSetting.cyberforums_marketplace_enabled
      return 0 if user.nil? || group.nil?
      return 0 unless configured_shop_group?(group)

      removed = revoke_stale_pm_access!(user, group)
      notify_chat_vendors_refresh(group: group, user: user, reason: "user_removed_from_group")
      removed
    end

    def self.revoke_stale_pm_access!(user, group)
      return 0 if user.nil? || group.nil? || user.staff?

      pm_topic_ids =
        Topic
          .with_deleted
          .where(archetype: Archetype.private_message)
          .where("topics.user_id IS NULL OR topics.user_id != ?", user.id)
          .joins(:topic_allowed_groups, :topic_allowed_users)
          .where(
            topic_allowed_groups: { group_id: group.id },
            topic_allowed_users: { user_id: user.id },
          )
          .distinct
          .pluck(:id)

      return 0 if pm_topic_ids.empty?

      removed = TopicAllowedUser.where(user_id: user.id, topic_id: pm_topic_ids).delete_all
      log_pm_access_revoked(user, group, removed) if removed > 0
      removed
    end

    def self.notify_chat_vendors_refresh(group:, user: nil, reason: "user_removed_from_group")
      api_base = SiteSetting.cyberforums_marketplace_chat_api_base.to_s.strip
      token = SiteSetting.cyberforums_marketplace_chat_proxy_token.to_s.strip
      return false if api_base.blank? || token.blank?

      group_name = group.name.to_s
      vendor_id = VendorFields.vendor_id_for(group)
      username = user&.username.to_s.presence

      work = -> do
        post_vendors_refresh!(
          api_base: api_base,
          token: token,
          group_name: group_name,
          vendor_id: vendor_id,
          username: username,
          reason: reason,
        )
      end

      if defined?(Scheduler::Defer)
        Scheduler::Defer.later("cyberforums_marketplace_vendors_refresh") { work.call }
      else
        work.call
      end
      true
    rescue StandardError => e
      Rails.logger.warn(
        "[cyberforums-marketplace] vendors refresh schedule error: #{e.class}: #{e.message}",
      )
      false
    end

    def self.post_vendors_refresh!(
      api_base:,
      token:,
      group_name:,
      vendor_id:,
      username: nil,
      reason: "user_removed_from_group"
    )
      uri = URI.join(api_base.end_with?("/") ? api_base : "#{api_base}/", "v1/internal/vendors/refresh")
      req = Net::HTTP::Post.new(uri)
      req["x-mc-flush-token"] = token
      req["Content-Type"] = "application/json"
      req["Accept"] = "application/json"
      req.body =
        {
          reason: reason,
          group: group_name,
          vendor_id: vendor_id,
          username: username,
        }.compact.to_json

      http = Net::HTTP.new(uri.host, uri.port)
      http.use_ssl = uri.scheme == "https"
      http.open_timeout = VENDOR_REFRESH_OPEN_TIMEOUT
      http.read_timeout = VENDOR_REFRESH_READ_TIMEOUT
      http.max_retries = 0 if http.respond_to?(:max_retries=)

      res = http.request(req)
      unless res.is_a?(Net::HTTPSuccess)
        Rails.logger.warn(
          "[cyberforums-marketplace] vendors refresh failed: status=#{res.code} group=#{group_name}",
        )
        return false
      end
      true
    rescue StandardError => e
      Rails.logger.warn(
        "[cyberforums-marketplace] vendors refresh error: #{e.class}: #{e.message} group=#{group_name}",
      )
      false
    end

    def self.log_pm_access_revoked(user, group, removed)
      Rails.logger.info(
        "[cyberforums-marketplace] revoked #{removed} stale PM TopicAllowedUser rows for user=#{user.username} group=#{group.name}",
      )
      UserHistory.create!(
        action: UserHistory.actions[:custom_staff],
        custom_type: "cyberforums_marketplace_shop_group",
        details: "action: revoke_stale_pm_access\ngroup: #{group.name}\nuser: #{user.username}\nremoved: #{removed}",
      )
    rescue StandardError => e
      Rails.logger.warn("[cyberforums-marketplace] revoke log failed: #{e.class}")
    end
  end
end
