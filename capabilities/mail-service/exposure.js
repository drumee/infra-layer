"use strict";
// Review-only deployment projection. This module never executes host commands.
const net = require("node:net");
const { validateMailService, fail } = require("./validation");
const roles = { smtp25: ["postfix", 25], submissions465: ["postfix", 465], submission587: ["postfix", 587], imaps993: ["dovecot", 993] };
function planMailExposure(input, options = {}) {
  const checked = validateMailService(input);
  if (!checked.valid) fail("MAIL_EXPOSURE_SPEC_INVALID");
  if (!options || Array.isArray(options) || typeof options !== "object" || Object.keys(options).some(k => k !== "published_ports")) fail("MAIL_EXPOSURE_OPTIONS_INVALID");
  const overrides = options.published_ports || {};
  if (!overrides || Array.isArray(overrides) || typeof overrides !== "object" || Object.keys(overrides).some(k => !Object.hasOwn(roles, k))) fail("MAIL_EXPOSURE_PORT_INVALID");
  for (const port of Object.values(overrides)) if (!Number.isInteger(port) || port < 1 || port > 65535 || [110, 143, 995].includes(port)) fail("MAIL_EXPOSURE_PORT_INVALID");
  const spec = checked.normalized, bindings = [], occupied = new Set();
  for (const [name, [service, target]] of Object.entries(roles)) {
    const listener = spec.listeners[name];
    if (!listener.enabled) continue;
    if (net.isIP(listener.address) !== 4) fail("MAIL_EXPOSURE_ADDRESS_INVALID");
    const published = overrides[name] || target;
    // Refuse ambiguous wildcard/specific-address collisions conservatively.
    if (occupied.has(published) || published === spec.networks.private_submission.port) fail("MAIL_EXPOSURE_PORT_COLLISION");
    occupied.add(published);
    bindings.push({ service, target, published, host_ip: listener.address, protocol: "tcp" });
  }
  return {
    contract: "drumee.mail-exposure-plan/1", review_only: true, activation_supported: !!(spec.filtering && spec.security && spec.mailbox_backup),
    ip_family: "ipv4", bindings,
    firewall: {
      public_tcp: bindings.map(b => ({ address: b.host_ip, host_port: b.published, container_port: b.target, service: b.service })),
      closed_tcp: [110, 143, 995],
      private_submission: { address: spec.networks.private_submission.address, port: spec.networks.private_submission.port, allowed_sources: [...spec.networks.private_submission.allowed_sources], deny_other_sources: true },
      publish_control_network: false,
      enforcement_points: ["host-input", "docker-forward-before-accept"],
      require_original_destination_match: true
    },
    prerequisites: ["PUBLIC_ACTIVATION_CONTRACT_REQUIRED", "HOST_FIREWALL_REVIEW_REQUIRED", "INBOUND_FILTERING_QUALIFICATION_REQUIRED", "PUBLIC_TLS_AND_DNS_APPROVAL_REQUIRED"],
    warnings: spec.networks.private_submission.allowed_sources.some(s => !s.endsWith("/32")) ? ["PRIVATE_SOURCE_RANGES_REQUIRE_EXPLICIT_ALLOCATION_REVIEW"] : []
  };
}
module.exports = { planMailExposure };
