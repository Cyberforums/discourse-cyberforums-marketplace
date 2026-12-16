# frozen_string_literal: true

require "rails_helper"

RSpec.describe CyberforumsMarketplace::CommerceController do
  fab!(:buyer, :user)
  fab!(:agent, :user)
  fab!(:outsider, :user)
  fab!(:shop) { Fabricate(:group, name: "shop-acme", messageable_level: 99) }

  let(:api_base) { "https://chat.example" }
  let(:proxy_token) { "secret-proxy-token-#{SecureRandom.hex(6)}" }

  before do
    SiteSetting.cyberforums_marketplace_enabled = true
    SiteSetting.cyberforums_marketplace_pm_commerce_sidebar_enabled = true
    SiteSetting.cyberforums_marketplace_chat_api_base = api_base
    SiteSetting.cyberforums_marketplace_chat_proxy_token = proxy_token

    shop.custom_fields["mc_wp_store_id"] = "101"
    shop.custom_fields["mc_vendor_id"] = "acme"
    shop.custom_fields["mc_enabled"] = true
    shop.save_custom_fields(true)
  end

  def create_shop_pm(creator: Discourse.system_user, group: shop, extra_users: [])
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

  def commerce_url(topic)
    "#{api_base}/v1/topics/#{topic.id}/commerce-context"
  end

  def sample_merchant_context
    {
      "ok" => true,
      "role" => "merchant",
      "thread_kind" => "inquiry",
      "buyer" => {
        "discourse_username" => buyer.username,
        "display_name" => "林小雨",
        "email_masked" => "l***@example.com",
      },
      "orders" => [
        {
          "id" => 10_077,
          "number" => "10077",
          "status" => "processing",
          "total" => "399.00",
          "currency" => "CNY",
          "admin_url" => "https://shop.example/wp-admin/post.php?post=10077",
        },
      ],
    }
  end

  def sample_buyer_context
    {
      "ok" => true,
      "role" => "buyer",
      "orders" => [
        {
          "id" => 10_077,
          "number" => "10077",
          "status" => "processing",
          "total" => "399.00",
          "currency" => "CNY",
          "view_url" => "https://shop.example/my-account/view-order/10077",
        },
      ],
    }
  end

  describe "GET /marketplace/topics/:topic_id/commerce-context" do
    it "rejects anonymous users with 403 without calling upstream BFF" do
      shop_pm = create_shop_pm(extra_users: [buyer])

      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(403)
      expect(response.body).not_to include(proxy_token)
    end

    it "returns uniform 404 for logged-in outsiders who cannot see the PM without calling upstream BFF" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      sign_in(outsider)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(404)
      expect(response.body).not_to include(proxy_token)
    end

    it "returns 404 when feature flags are disabled, topic is missing, or topic is not a PM" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])
      public_topic = Fabricate(:topic)

      sign_in(agent)

      get "/marketplace/topics/#{public_topic.id}/commerce-context.json"
      expect(response.status).to eq(404)

      get "/marketplace/topics/99999999/commerce-context.json"
      expect(response.status).to eq(404)

      SiteSetting.cyberforums_marketplace_pm_commerce_sidebar_enabled = false
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"
      expect(response.status).to eq(404)

      SiteSetting.cyberforums_marketplace_pm_commerce_sidebar_enabled = true
      SiteSetting.cyberforums_marketplace_enabled = false
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"
      expect(response.status).to eq(404)
    end

    it "proxies commerce-context for a shop group member with internal headers and never leaks the token" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])
      payload = sample_merchant_context

      stub =
        stub_request(:get, commerce_url(shop_pm)).with(
          headers: {
            "X-Mc-Flush-Token" => proxy_token,
            "X-Mc-Viewer-Username" => agent.username,
            "Accept" => "application/json",
          },
        ).to_return(
          status: 200,
          body: payload.to_json,
          headers: { "Content-Type" => "application/json" },
        )

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(200)
      expect(stub).to have_been_requested.once
      expect(response.parsed_body).to eq(payload)
      expect(response.body).not_to include(proxy_token)
    end

    it "proxies commerce-context for a legitimate PM buyer participant" do
      shop_pm = create_shop_pm(extra_users: [buyer])
      payload = sample_buyer_context

      stub =
        stub_request(:get, commerce_url(shop_pm)).with(
          headers: {
            "X-Mc-Flush-Token" => proxy_token,
            "X-Mc-Viewer-Username" => buyer.username,
            "Accept" => "application/json",
          },
        ).to_return(
          status: 200,
          body: payload.to_json,
          headers: { "Content-Type" => "application/json" },
        )

      sign_in(buyer)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(200)
      expect(stub).to have_been_requested.once
      expect(response.parsed_body).to eq(payload)
      expect(response.body).not_to include(proxy_token)
    end

    it "immediately returns 404 once a shop agent is removed from the shop group (user_removed_from_group)" do
      shop.add(agent)
      shop_pm = create_shop_pm(creator: Discourse.system_user, extra_users: [buyer, agent])

      context_stub =
        stub_request(:get, commerce_url(shop_pm)).with(
          headers: {
            "X-Mc-Flush-Token" => proxy_token,
            "X-Mc-Viewer-Username" => agent.username,
          },
        ).to_return(
          status: 200,
          body: sample_merchant_context.to_json,
          headers: { "Content-Type" => "application/json" },
        )

      refresh_stub =
        stub_request(:post, "#{api_base}/v1/internal/vendors/refresh").with(
          headers: {
            "X-Mc-Flush-Token" => proxy_token,
            "Content-Type" => "application/json",
          },
        ).to_return(status: 200, body: { ok: true }.to_json)

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"
      expect(response.status).to eq(200)
      expect(context_stub).to have_been_requested.once

      shop.remove(agent)

      expect(refresh_stub).to have_been_requested.once
      expect(TopicAllowedUser.exists?(topic_id: shop_pm.id, user_id: agent.id)).to eq(false)

      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"
      expect(response.status).to eq(404)
      expect(response.body).not_to include(proxy_token)
      expect(context_stub).to have_been_requested.once

      # Buyer participant keeps access after the departed agent is revoked.
      buyer_stub =
        stub_request(:get, commerce_url(shop_pm)).with(
          headers: {
            "X-Mc-Flush-Token" => proxy_token,
            "X-Mc-Viewer-Username" => buyer.username,
          },
        ).to_return(
          status: 200,
          body: sample_buyer_context.to_json,
          headers: { "Content-Type" => "application/json" },
        )

      sign_in(buyer)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"
      expect(response.status).to eq(200)
      expect(buyer_stub).to have_been_requested.once
    end

    it "returns 404 when BFF proxy token is not configured" do
      SiteSetting.cyberforums_marketplace_chat_proxy_token = ""
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(404)
    end

    it "returns 404 thread_not_found when upstream BFF responds with 404" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      stub_request(:get, commerce_url(shop_pm)).to_return(
        status: 404,
        body: { ok: false, error: "not_found" }.to_json,
      )

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(404)
      expect(response.parsed_body).to eq("ok" => false, "code" => "thread_not_found")
      expect(response.body).not_to include(proxy_token)
    end

    it "returns 502 upstream_error without leaking upstream body or token on upstream 5xx" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      stub_request(:get, commerce_url(shop_pm)).to_return(
        status: 503,
        body: "upstream failure token=#{proxy_token}",
      )

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(502)
      expect(response.parsed_body).to eq(
        "ok" => false,
        "code" => "upstream_error",
        "status" => 503,
      )
      expect(response.body).not_to include(proxy_token)
    end

    it "returns 502 upstream_bad_json when upstream returns invalid JSON" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      stub_request(:get, commerce_url(shop_pm)).to_return(status: 200, body: "<html>bad</html>")

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(502)
      expect(response.parsed_body).to eq("ok" => false, "code" => "upstream_bad_json")
      expect(response.body).not_to include(proxy_token)
    end

    it "returns 504 upstream_timeout without leaking token when upstream times out" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      stub_request(:get, commerce_url(shop_pm)).to_timeout

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(504)
      expect(response.parsed_body).to eq("ok" => false, "code" => "upstream_timeout")
      expect(response.body).not_to include(proxy_token)
    end

    it "returns 502 upstream_unreachable without leaking token on network connection error" do
      shop.add(agent)
      shop_pm = create_shop_pm(extra_users: [buyer])

      stub_request(:get, commerce_url(shop_pm)).to_raise(Errno::ECONNREFUSED)

      sign_in(agent)
      get "/marketplace/topics/#{shop_pm.id}/commerce-context.json"

      expect(response.status).to eq(502)
      expect(response.parsed_body).to eq("ok" => false, "code" => "upstream_unreachable")
      expect(response.body).not_to include(proxy_token)
    end
  end
end
