# frozen_string_literal: true

RSpec.describe GroupsController do
  fab!(:admin)
  fab!(:owner, :user)
  fab!(:shop) { Fabricate(:group, name: "shop-acme", full_name: "Acme") }

  before do
    SiteSetting.cyberforums_marketplace_enabled = true
    shop.add_owner(owner)
    shop.custom_fields["mc_enabled"] = false
    shop.custom_fields["mc_sla_hours"] = 24
    shop.custom_fields["mc_order_sla_hours"] = 24
    shop.custom_fields["mc_rate_limit"] = 10
    shop.custom_fields["mc_owner_review"] = true
    shop.save_custom_fields(true)
  end

  it "forbids non-admin group owners from mutating mc_* custom fields via PUT /groups/:id.json" do
    sign_in(owner)

    %w[mc_enabled mc_sla_hours mc_order_sla_hours mc_rate_limit mc_owner_review].each do |field|
      put "/groups/#{shop.id}.json", params: { group: { custom_fields: { field => "99" } } }
      expect(response.status).to eq(403)
    end

    shop.reload
    expect(shop.custom_fields["mc_enabled"]).to eq(false)
    expect(shop.custom_fields["mc_sla_hours"]).to eq(24)
    expect(shop.custom_fields["mc_order_sla_hours"]).to eq(24)
    expect(shop.custom_fields["mc_rate_limit"]).to eq(10)
    expect(shop.custom_fields["mc_owner_review"]).to eq(true)
  end

  it "allows non-admin group owners to update standard group attributes" do
    sign_in(owner)

    put "/groups/#{shop.id}.json", params: { group: { bio_raw: "Updated store bio" } }
    expect(response.status).to eq(200)
    expect(shop.reload.bio_raw).to eq("Updated store bio")
  end

  it "allows admins to update mc_* custom fields via PUT /groups/:id.json" do
    sign_in(admin)

    put "/groups/#{shop.id}.json",
        params: {
          group: {
            custom_fields: {
              mc_enabled: true,
              mc_sla_hours: 12,
              mc_order_sla_hours: 6,
              mc_rate_limit: 50,
              mc_owner_review: false,
            },
          },
        }

    expect(response.status).to eq(200)
    shop.reload
    expect(shop.custom_fields["mc_enabled"]).to eq(true)
    expect(shop.custom_fields["mc_sla_hours"]).to eq(12)
    expect(shop.custom_fields["mc_order_sla_hours"]).to eq(6)
    expect(shop.custom_fields["mc_rate_limit"]).to eq(50)
    expect(shop.custom_fields["mc_owner_review"]).to eq(false)
  end
end
