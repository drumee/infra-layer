# INFRA-VPN-01 — Security and exact flow policy

The tunnel grants no application access. Both directions use an owned inet table `infra_vpn`, at input/output/forward priority -200. Existing rulesets are never flushed/replaced. IPv4 forwarding is already enabled by Docker on both hosts and must remain unchanged; IPv6 forwarding is currently zero. No NAT or forwarding switch is added by this candidate.

## Flow matrix

| Source → destination | Protocol | Policy |
|---|---|---|
| 159.173.81.93:51821 → 15.235.100.230:51820 | UDP/IPv4 | Allow exact transport tuple on ens3, then WireGuard peer authentication |
| 15.235.100.230:51820 → 159.173.81.93:51821 | UDP/IPv4 | Only established return traffic on ens16 |
| Any other source/family → local WG UDP port | UDP | Drop, including IPv6 |
| Exact private peer ↔ local private address | ICMP echo/errors | Allow, inbound limited to 10/s, burst 20 |
| Tunnel → SSH/HTTP/SMTP/IMAPS/Ghost/MySQL/Redis/admin/other local ports | Any application | Drop, even with a valid peer key |
| Tunnel → Docker or third network / Internet | Any forwarded traffic | Drop before Docker forwarding accept rules |
| Third network → tunnel | Any forwarded traffic | Drop |
| Peer private address while tunnel is down | Outbound/forwarded | Drop; no public default-route fallback |
| Existing unrelated flows | Existing protocols | Existing policy retained |

Exact proposed own-table files: [Oxymot](../../deployment/vpn/oxymot.rules.nft), [Somanos](../../deployment/vpn/somanos.rules.nft). The generic runtime additionally inserts this single identified rule into Oxymot's existing drop-policy input chain:

```nft
insert rule inet oxymot_guard input iifname "ens3" ip saddr 159.173.81.93 ip daddr 15.235.100.230 udp sport 51821 udp dport 51820 counter accept comment "INFRA-VPN-01:wg-infra:transport"
```

An accept in a separate nftables base chain cannot override a later drop policy; this narrow anchor is therefore necessary. It is not a replacement of the SMTP guard. Somanos has no corresponding existing input drop chain in the audit. No application exception is added. Docker DNAT can move a packet from INPUT to FORWARD, so the FORWARD fence is mandatory as well as INPUT filtering.

The coordinator refuses an unowned same-name table or anchor, changed policy ownership, symlink/unsafe paths, unsafe key permissions, duplicate interface, conflicting host routes, malformed keys and broad AllowedIPs. A root-owned intent and operation lock protect retries/concurrent operations. The owned nft transaction is syntax-checked, then applied atomically. An incomplete firewall intent is recoverable by the same reviewed operation; no unrelated table is deleted. A digest ignoring dynamic counters detects own-table drift in health/up. Health never repairs policy automatically.

## Key management

Create a unique key locally on each VPS with the existing `wg genkey` implementation; root-only directory 0700, private file 0600, no symlinks/hard links. Exchange only public keys through independently authenticated/pinned administrative SSH. Compare SHA-256 of decoded public keys on both ends before activating the completed profiles. No private key, `wg showconf`, `wg show ... dump` or full secret configuration enters Git/logs/reports.

No preshared key is enabled in this candidate. An additional shared secret would require distribution, rotation and recovery procedures; the normal WireGuard peer-key authentication is retained. Adding one later is a distinct reviewed change.

Key generation refuses overwrite. Rotation/revocation is independent of hostnames, SMTP identities and application lifecycle. Stop only the owned VPN, preserve the old key locally under root protection, generate a new local pair, exchange/verify its public key, update the exact peer entry, remove the old peer, then restart/qualify the owned tunnel. Retained old local keys are recovery material, not active authorizations. Revocation removes the peer on the other host before any further use; a stolen/lost key must never be restored to service.

Private keys are never transferred between machines, including for configuration backup. Keep a protected local recovery copy if needed; off-host recovery records contain public profiles/units/checksums only. Following host/disk loss, generate a new local identity and replace/revoke the peer through independent approval.

## Provider and recovery gates

The owner confirmed KVM availability for both VPS and that the provider firewall is inactive. This is an administrative confirmation, not an API/console exercise by the agent. No provider rule change is proposed. ACME/DNS credentials are not reused. Reconfirm this state and access usability before production. If enabled, propose only the exact IPv4 UDP peer tuple and established return equivalent supported by OVH; preserve every existing rule. Actual provider changes require their own exact reception. Do not solve an unknown provider block by allowing an entire source network or disabling filtering.

Future SMTP/backup flows require separate source/destination /32, port and direction, application authentication, TLS where appropriate, quota and isolation qualification. They remain denied here. No SSH administration through the tunnel is enabled; public restricted SSH and provider recovery remain independent.

## Future container consumers

A Docker consumer is not automatically a host-identity VPN peer. In particular, Ghost's 172.x source cannot simply be admitted by adding a TCP rule: the current /32 cryptokey routing and all-forwarding fence intentionally reject it. A later lot must select a narrowly scoped host-local authenticated connector/proxy or another independently reviewed per-flow architecture. Do not broaden AllowedIPs to overlapping Docker subnets, enable general forwarding or add NAT as an implicit workaround. No connector is installed here.

Future host-to-host grants require a new received policy version with explicit source/destination /32, protocol, destination port, direction, application identity/authentication and tests. The current schema has no arbitrary hooks, route commands or application-flow override; unknown fields are refused.
