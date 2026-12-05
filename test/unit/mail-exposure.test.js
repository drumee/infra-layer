"use strict";
const test = require("node:test"), assert = require("node:assert/strict");
const { planMailExposure } = require("../../capabilities/mail-service/exposure");
const fixture = require("../../docs/mail-01/examples/service.valid.json");
function spec() { const s = structuredClone(fixture); for (const l of Object.values(s.listeners)) l.enabled = true; return s; }
test("mail exposure projects only named public services without activation", () => {
  const s = spec(), before = JSON.stringify(s), p = planMailExposure(s);
  assert.deepEqual(p.bindings.map(b => b.published), [25, 465, 587, 993]);
  assert.equal(p.review_only, true); assert.equal(p.activation_supported, false);
  assert.equal(p.firewall.publish_control_network, false);
  assert.deepEqual(p.firewall.closed_tcp, [110, 143, 995]);
  assert.equal(JSON.stringify(s), before);
});
test("mail exposure respects disabled listeners", () => {
  const s = spec(); s.listeners.smtp25.enabled = false;
  assert.equal(planMailExposure(s).bindings.length, 3);
});
test("mail exposure supports deployment port translation and records both sides", () => {
  const p = planMailExposure(spec(), { published_ports: { smtp25: 10025, imaps993: 10993 } });
  assert.deepEqual(p.bindings.map(b => [b.target,b.published]), [[25,10025],[465,465],[587,587],[993,10993]]);
  assert.equal(p.firewall.require_original_destination_match, true);
});
test("mail exposure refuses collisions including the private relay", () => {
  for (const port of [465,spec().networks.private_submission.port]) assert.throws(() => planMailExposure(spec(), {published_ports:{smtp25:port}}), {code:"MAIL_EXPOSURE_PORT_COLLISION"});
});
test("mail exposure refuses forbidden and malformed mappings", () => {
  for (const port of [110,143,995,0,65536,1.5,"25"]) assert.throws(() => planMailExposure(spec(), {published_ports:{smtp25:port}}), {code:"MAIL_EXPOSURE_PORT_INVALID"});
  assert.throws(() => planMailExposure(spec(), {published_ports:{admin:1234}}));
  assert.throws(() => planMailExposure(spec(), {apply:true}));
});
test("mail exposure retains source restrictions and flags broad allocations", () => {
  const s = spec(), p = planMailExposure(s);
  assert.deepEqual(p.firewall.private_submission.allowed_sources,s.networks.private_submission.allowed_sources);
  assert.equal(p.firewall.private_submission.deny_other_sources,true);
  assert.throws(() => planMailExposure({...s,ip_family:"ipv6"}));
});
