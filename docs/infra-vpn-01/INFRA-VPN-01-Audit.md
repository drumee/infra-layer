# INFRA-VPN-01 — Read-only audit

Audit performed on 28 December 2026, beginning at approximately 18:48 UTC. Both target servers were interrogated through existing authenticated SSH with read-only commands. No audit script/package/key/configuration was copied onto production. Raw evidence remains private on testbox; [allowlisted baseline](audit-public.json) and [before/after preservation](qualification-public.json) are versioned.

| Item | Oxymot | Author VPS |
|---|---|---|
| OS / qualified hostname | Debian 13 / oxymot-fr | Debian 13 / somanos-com |
| Kernel | 6.12.118+deb13-cloud-amd64 | 6.12.86+deb13-amd64 |
| Public IPv4/interface | 15.235.100.230, ens3, /32 DHCP | 159.173.81.93, ens16, /21 DHCP |
| IPv4 default gateway | 15.235.100.1 | 159.173.80.1 |
| IPv6 observed | 2607:5300:205:200::d222/128; static IPv6 default | DHCP/RA addresses including 2001:41d0:ab00::4:0:24a; link-local RA default |
| MTU | 1500 | 1500 |
| CPU / memory | 4 vCPU, ~8.1 GB RAM | 2 vCPU, ~4.1 GB RAM |
| Available RAM sample | ~5.77 GB | ~2.95 GB |
| Available disk sample | ~57.9 GB | ~35.9 GB |
| Docker | 29.9.2, 12 existing containers | 29.10.2, 2 existing containers |
| WireGuard | Signed in-tree module available; tools absent | Same |
| IPv4 / IPv6 forwarding | 1 / 0, already configured | 1 / 0, already configured |
| Existing VPN configuration directories | No wireguard/openvpn/tailscale directory found | Same |
| Failed units | Pre-existing oxymot-v2-pull.service | None |

Both IPv4 addresses are DHCP-configured with finite lifetimes; their historical continuity is observed, not a provider guarantee of permanent allocation. Do not convert either interface to static configuration. Refresh the actual source/address/default route and provider allocation before deployment; address changes require coordinated endpoint and exact firewall update. No change of DNS or public identity is proposed.

## Routing and overlap

IPv4 policy rules are local/main/default. Full IPv4/IPv6 rules and all routing tables are retained privately. The public route to the other VPS uses the existing public gateway/interface/source; there is no private interconnection.

Oxymot Docker networks include 172.17/16, 172.18/16, 172.19/16, 172.20/16, 172.21/16, 172.22/16 and 10.77.7/24. Somanos has 172.17/16, 172.18/16 and 172.19/16. Their overlapping 172.x networks remain host-local and must never be routed together. Neither proposed 10.200.0.1/32 nor 10.200.0.2/32 overlaps the observed local addressing/routes/Docker ranges. No wg-infra interface or proposed UDP listener was found. The runtime additionally refuses conflicting non-default routes on activation.

## Existing filtering

Oxymot uses an existing `inet oxymot_guard input` chain, priority 0, default drop, with restricted SSH, public web, protocol diagnostics and identified MAIL exceptions. The SMTP-owned `inet infra_mail_pilot` input/forward fences and Docker ip/ip6 tables must remain intact. The planned WireGuard UDP exception therefore needs one identified insertion in the existing input chain; a separate base-chain accept cannot override its drop policy.

Somanos has Docker's ip/ip6 filtering/NAT and no independent host input drop chain in the observed nft ruleset. The candidate adds only a dedicated tunnel/transport fence. Both systems have pre-existing Docker NAT/forwarding; this candidate neither enables nor replaces them. UDP 51820/51821 are unused in the baseline.

The owner confirms KVM console availability on both servers and an inactive OVH provider firewall. No provider API/console operation was performed and no provider change is proposed. Reconfirm usable console access and provider state before activation. ACME/DNS credentials were not read or reused.

## Configuration and operational baseline

The persistent network is cloud-init/Netplan managed, including `/etc/netplan/50-cloud-init.yaml`. Hashes/metadata of network configuration files, hosts and nftables configuration were recorded without publishing raw contents. NSS and resolver configuration were inventoried and left unchanged. This audit identified no independently tested generic network-configuration backup/restore facility; existing application/mail backups are not treated as a network rollback mechanism. The production plan captures only the VPN's own scoped preimages and existing policy identities before change.

Active/failed services, sockets, package candidates, timers, forwarding, interfaces and mount/resources are retained in the private audit. Existing SMTP/IMAPS, web, Ghost/MySQL, ACME and backup/monitor services are preserved. No container environment, private key, credential registry or message content was collected.

External HTTP observations before/after isolation: oxymot.fr, its blog, somanos.com and /blog/ all return 200. Submission 587 and IMAPS 993 validate their existing trusted certificate and hostname; EHLO/PTR remain mail.oxymot.fr. No AUTH/DATA/email was sent. This is availability evidence, not mail deliverability qualification.

The final read-only comparison passes for both hostnames, network files, all existing container identities/start times/health, Docker network inventories, IPv4/IPv6 defaults and rules, forwarding, normalized firewall policy, NSS/resolver and public peer route. No VPN configuration/package was introduced on production. Read-only APT simulations on both VPS confirm exactly one new package, wireguard-tools, with zero upgrades/removals; see [simulation receipt](apt-simulation.json).

## MAIL-07C-R gate

The backup/monitor failures repaired by MAIL-07C-R are no longer listed as failed in this audit. Its daily backup timer remains scheduled for 29 December 01:15 UTC; its collection remains at 02:10 UTC on Oxymot and 02:12 UTC on testbox. This lot does not trigger/reset/reschedule those services or close their reception. The scheduled collection and resulting SMTP baseline must be reviewed before any production VPN operation.
