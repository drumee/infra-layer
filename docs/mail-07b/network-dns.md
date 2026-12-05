# Pilot network, DNS and provider gates

Pilot endpoint: **mail-pilot.oxymot.fr**, IPv4 **15.235.100.230**.
Mailbox: **test@pilot.oxymot.fr**, quota256MiB, local postmaster/abuse/dmarc aliases.
Only pilot.oxymot.fr is hosted by the new service. Existing oxymot.fr MX remain
`mx1.mail.ovh.net` priority1, `mx2.mail.ovh.net` priority5 and `mx3.mail.ovh.net`
priority100; root SPF remains `v=spf1 include:mx.ovh.com -all`.

Authoritative reads from dns111.ovh.net and ns111.ovh.net confirm wildcard A and
AAAA, no pilot MX and no root/pilot DMARC TXT. Initial local resolver timeouts
were retained and resolved by authoritative queries; a timeout was not interpreted
as a missing record. Current PTR is `vps-c5f4cd75.vps.ovh.ca` (TTL86400).

The proposed records are in [pilot.zone.proposed](pilot.zone.proposed), including
the actual generated public DKIM key. The corresponding private key is in the
protected bundle only. Use selector pilot20261205 and a separate RSA2048 key.
DMARC p=none with strict alignment and local aggregate-report alias is an initial
monitoring policy; the audit found no existing applicable parent policy to weaken.
Re-read immediately before any authorized publication and refuse a downgrade if
that has changed.

## IPv6 and wildcard handling

Do not publish mail AAAA. Inspect the provider's zone export to distinguish
explicit pilot-owner records from wildcard synthesis. Add an explicit A at
mail-pilot.oxymot.fr; remove an explicit AAAA **only at that exact pilot owner**
if present and approved. Preserve the shared wildcard and root AAAA. An existing
owner suppresses wildcard synthesis for other types, as specified by
[RFC4592](https://www.rfc-editor.org/rfc/rfc4592.html). Verify authoritative and
external recursive AAAA NODATA; allow cached old wildcard AAAA (TTL3600) to expire
before normal-client acceptance. The ACME-only HTTP vhost listens on both existing
web families so a cached AAAA does not require changing global web routing.

## Ports and firewall

| Path | Proposed disposition |
| --- | --- |
| Public IPv4 TCP/25 | MX reception, STARTTLS, no remote-MX authentication requirement |
| Public IPv4 TCP465/587 | TLS/AUTH submission with sender grants |
| Public IPv4 TCP993 | IMAPS |
| Public IPv6 mail | Deny; no AAAA/client IPv6 claim |
|110/143/995 | Closed |
|1587 | Private bridge gateway10.77.7.1 only; exact authorized source10.77.7.10/32 plus TLS/AUTH |
| Policy, signer, Rspamd/Redis/admin | No host bindings; internal control network |

10.77.7/24 does not overlap observed target routes. Postfix's planned edge address
is10.77.7.254. No existing application is attached to this new network. The generic
private account allocation is reserved; it does not trust existing Docker CIDRs.

[firewall.proposed.nft](firewall.proposed.nft) adds an owned table and one narrowly
scoped IPv4 grant to the existing host input chain. The new forwarding hook runs
before Docker accept paths and checks original pre-DNAT public destination/port;
direct routing to private container IPs is denied. It neither flushes the ruleset
nor changes Docker/SSH/web policies. Installation must verify table absence,
baseline chain structure, unique comment/rule identity and the final dry-run hash.
Rollback deletes only those owned additions. Do not globally restore an old
Docker ruleset over subsequently changed application networks.

## TCP/25, PTR and reputation

Provider restrictions are **NOT_VERIFIED**, not declared blocked or unrestricted.
OVHcloud's [global VPS FAQ](https://docs.ovhcloud.com/en/guides/bare-metal-cloud/virtual-private-servers/vps-faq)
describes generally available25 outside Local Zones; the
[US FAQ](https://docs.us.ovhcloud.com/en/bare-metal-cloud/vps/faq) describes a default
block and support unblocking. Account/product/region and anti-abuse status must be
confirmed in the actual console. Neither document proves this specific service's
current path. Direct-MX delivery requires25;587 is not a substitute MX transport.
Never bypass a provider prohibition. If25 is blocked, stop direct-emission
activation and request an official permitted configuration or suitable hosting;
keep existing production provider service unchanged.

The owner/provider must set the outgoing IPv4 PTR to mail-pilot.oxymot.fr after
A is effective. OVH verifies the forward address before accepting a reverse, per
its [PTR procedure](https://docs.ovhcloud.com/en/guides/bare-metal-cloud/virtual-private-servers/configuring-reverse-dns).
Keep the original reverse for rollback. Do not change the IPv6 reverse for this
IPv4-only pilot. The IP is directly assigned; no upstream NAT rule is indicated.
Docker's normal IPv4 egress NAT must be verified to use15.235.100.230 after approval.

IP reputation is **NOT_VERIFIED**. The official Spamhaus lookup could not be
retrieved by the available web tool; no negative result or clean-IP claim is
inferred. The owner or authorized activation operator must inspect the official
lookup and provider anti-abuse state before provider-delivery trials. Do not query
restricted DNSBL services through prohibited public resolvers or evade restrictions.
Actual Gmail/Yahoo mailbox placement is a separate acceptance criterion.
