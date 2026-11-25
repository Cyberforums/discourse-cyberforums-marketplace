# frozen_string_literal: true

RSpec.describe CyberforumsMarketplace::ShopGroup do
  fab!(:user)

  before { SiteSetting.cyberforums_marketplace_enabled = true }

  it "recognises shop groups by prefix" do
    expect(described_class.shop_group?(Fabricate(:group, name: "shop-acme"))).to eq(true)
    expect(described_class.shop_group?(Fabricate(:group, name: "designers"))).to eq(false)
  end

  it "applies the pilot settings and allows PM tags" do
    SiteSetting.pm_tags_allowed_for_groups = "3"
    group = Fabricate(:group, name: "shop-acme", visibility_level: Group.visibility_levels[:public])
    described_class.apply_preset!(group)
    group.reload
    expect(group.visibility_level).to eq(Group.visibility_levels[:members])
    expect(group.members_visibility_level).to eq(Group.visibility_levels[:members])
    expect(group.messageable_level).to eq(3)
    expect(group.default_notification_level).to eq(NotificationLevels.all[:watching])
    expect(group.public_admission).to eq(false)
    expect(group.allow_membership_requests).to eq(false)
    expect(SiteSetting.pm_tags_allowed_for_groups.split("|")).to contain_exactly("3", group.id.to_s)
  end

  it "does not duplicate the PM tag entry" do
    group = Fabricate(:group, name: "shop-acme")
    described_class.allow_pm_tags!(group)
    described_class.allow_pm_tags!(group)
    expect(SiteSetting.pm_tags_allowed_for_groups.split("|").count(group.id.to_s)).to eq(1)
  end

  it "does not touch groups created in the forum (the forum is not a shop entry point)" do
    group =
      Fabricate(:group, name: "shop-manual", visibility_level: Group.visibility_levels[:public])
    expect(group.reload.visibility_level).to eq(Group.visibility_levels[:public])
  end

  it "never removes anyone from a shop group (no real-name gate)" do
    shop = Fabricate(:group, name: "shop-acme")
    shop.add(user)
    admin = Fabricate(:admin)
    shop.add(admin)
    expect(shop.reload.users).to include(user, admin)
    expect(SiteSetting.respond_to?(:cyberforums_marketplace_verified_group)).to eq(false)
  end

  describe "user_removed_from_group PM access cleanup" do
    fab!(:agent, :user)
    fab!(:buyer, :user)
    fab!(:admin)
    fab!(:moderator)
    fab!(:shop) { Fabricate(:group, name: "shop-acme", messageable_level: 99) }

    before do
      shop.custom_fields["mc_wp_store_id"] = "101"
      shop.custom_fields["mc_vendor_id"] = "acme"
      shop.custom_fields["mc_enabled"] = true
      shop.save_custom_fields(true)
      SiteSetting.cyberforums_marketplace_chat_proxy_token = ""
    end

    def create_shop_pm(creator:, group: shop, extra_users: [])
      topic =
        PostCreator.create!(
          creator,
          title: "店铺咨询 #{SecureRandom.hex(4)}",
          raw: "请问这个商品什么时候发货？",
          archetype: Archetype.private_message,
          target_group_names: [group.name],
          skip_validations: true,
        ).topic
      extra_users.each do |u|
        TopicAllowedUser.find_or_create_by!(topic_id: topic.id, user_id: u.id)
      end
      topic
    end

    it "removes stale TopicAllowedUser for departed shop agents without touching buyer or unrelated PMs" do
      shop.add(agent)
      shop_pm = create_shop_pm(creator: Discourse.system_user, extra_users: [buyer, agent])
      unrelated_pm =
        PostCreator.create!(
          buyer,
          title: "普通私信 #{SecureRandom.hex(4)}",
          raw: "朋友间私聊",
          archetype: Archetype.private_message,
          target_usernames: [agent.username],
          skip_validations: true,
        ).topic

      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: agent.id)).to eq(true)

      shop.remove(agent)

      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: agent.id)).to eq(false)
      expect(Guardian.new(agent).can_see?(shop_pm.reload)).to eq(false)
      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: buyer.id)).to eq(true)
      expect(TopicAllowedUser.exists?(topic_id: unrelated_pm.id, user_id: agent.id)).to eq(true)
    end

    it "does not remove the topic creator (buyer themselves) from their own PM" do
      shop.add(agent)
      buyer_started_pm = create_shop_pm(creator: agent)
      TopicAllowedUser.find_or_create_by!(topic_id: buyer_started_pm.id, user_id: agent.id)

      shop.remove(agent)

      expect(TopicAllowedUser.exists?(topic_id: buyer_started_pm.id, user_id: agent.id)).to eq(true)
    end

    it "does not remove staff (admins or moderators) from TopicAllowedUser" do
      shop.add(admin)
      shop.add(moderator)
      shop_pm = create_shop_pm(creator: Discourse.system_user, extra_users: [admin, moderator])

      shop.remove(admin)
      shop.remove(moderator)

      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: admin.id)).to eq(true)
      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: moderator.id)).to eq(true)
    end

    it "ignores non-shop groups and unconfigured shop-prefixed groups" do
      other_group = Fabricate(:group, name: "designers", messageable_level: 99)
      other_group.add(agent)
      other_pm = create_shop_pm(creator: Discourse.system_user, group: other_group, extra_users: [agent])

      unmapped_shop = Fabricate(:group, name: "shop-unmapped", messageable_level: 99)
      unmapped_shop.add(agent)
      unmapped_pm =
        create_shop_pm(creator: Discourse.system_user, group: unmapped_shop, extra_users: [agent])

      other_group.remove(agent)
      unmapped_shop.remove(agent)

      expect(TopicAllowedUser.exists?(topic_id: other_pm.id, user_id: agent.id)).to eq(true)
      expect(TopicAllowedUser.exists?(topic_id: unmapped_pm.id, user_id: agent.id)).to eq(true)
    end

    it "notifies BFF vendors refresh when chat api base and proxy token are configured" do
      SiteSetting.cyberforums_marketplace_chat_api_base = "https://chat.example"
      SiteSetting.cyberforums_marketplace_chat_proxy_token = "secret-flush-token"
      shop.add(agent)

      stub =
        stub_request(:post, "https://chat.example/v1/internal/vendors/refresh").with(
          headers: {
            "X-Mc-Flush-Token" => "secret-flush-token",
            "Content-Type" => "application/json",
          },
        ).to_return(status: 200, body: { ok: true }.to_json)

      shop.remove(agent)

      expect(stub).to have_been_requested.once
    end

    it "logs a warning and never blocks group removal when BFF refresh times out or fails" do
      SiteSetting.cyberforums_marketplace_chat_api_base = "https://chat.example"
      SiteSetting.cyberforums_marketplace_chat_proxy_token = "secret-flush-token"
      shop.add(agent)
      shop_pm = create_shop_pm(creator: Discourse.system_user, extra_users: [agent])

      stub_request(:post, "https://chat.example/v1/internal/vendors/refresh").to_timeout
      allow(Rails.logger).to receive(:warn)

      expect { shop.remove(agent) }.not_to raise_error
      expect(shop.reload.users).not_to include(agent)
      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: agent.id)).to eq(false)
      expect(Rails.logger).to have_received(:warn).with(/vendors refresh error/)
    end
  end
end
