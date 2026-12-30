# INFRA-VPN-01 — Candidate reception

**Verdict: `INFRA_VPN_01_CANDIDATE_QUALIFIED`.** This qualifies the isolated candidate and read-only production preservation. It is not a production VPN PASS, an SMTP/Ghost connection or authorization to deploy. Stop at F pending explicit candidate/plan reception and completion/review of the MAIL-07C-R scheduled observation.

## Exact candidate

- Runtime/deployment source: `2fe594a041756129aeb50baee223335c5df35d61` on `feat/infra-vpn-01`, based on MAIL evidence commit `1e5c331`.
- Runtime SHA-256: `749179f6f6c3e43efddf5aa03b969696d43b42a9f889113958511bc2c97b0034`.
- Deterministic archive SHA-256: `4bd6859e50f630897f7b49448a65f72e894c234d65c1722c1ba1666e8277bc15`.
- Manifest SHA-256: `7f6a9a87bc2003de49597904d89b14458f56242f4ba80de649f80337b3f127bd`.
- Bundle: 6,106 bytes, nine deployment files plus manifest; no test helper, report, key, credential or message.
- [Per-member manifest](delivery-manifest.json) and [off-host package reception](package-reception.json).

The archive was independently built twice from the exact Git commit with identical bytes. Every archive member/hash/owner/mode was checked on testbox. The runtime and all four unit templates match the actual VM-tested files byte for byte. Public examples intentionally contain null peer public keys: activation is refused until locally generated production public keys are verified/exchanged after approval. No laboratory key is a production key.

The proposed Debian amd64 package is `wireguard-tools=1.0.20210914-3`, 84,924 bytes, package SHA-256 `4fc58e193786a86465596c83ebfc10bfcb5241b918e9a4b60113f62e98046fe1`, as reported by signed APT metadata in the bench. Existing Python/iproute2/nftables are reused. The production APT simulation must still match and must not upgrade unrelated packages.

## Bench and evidence

A new owned KVM guest `infra-vpn-01-vm` was created on testbox over a copied immutable base and a fresh 24-GB sparse overlay. Guest RAM is 768 MiB; outer cap is 1 GiB/one CPU. It uses Debian 13, kernel **6.12.116+deb13-amd64**, WireGuard tools 1.0.20210914 and Docker 29.10.2. The existing MAIL/other benches and production resources were preserved.

After package bootstrap, the VM's outer network was disconnected and it had no host port publication. Two endpoints are represented by the root network namespace and a peer namespace, plus an unapproved third namespace, over benchmark 198.18.0/24 and private IPv6 underlay. Namespace peers share this laboratory VM/kernel/filesystem: this is not a claim of physical host isolation. Real production keys will be generated separately on their originating VPS.

A real Docker container/network/published-port sentinel provides a positive public path and a negative tunnel/DNAT path. Real kernel WireGuard, nftables, exact host routes, keys and systemd services/timer are exercised. No application consumer, SMTP configuration or Ghost setting is required by the runtime.

Machine-generated proofs: [read-only audit](audit-public.json), [laboratory/reboot/preservation receipt](qualification-public.json), [archive reception](package-reception.json). The main suite has 41 passing checks, followed by 11 complementary passing checks (52 total) for actual stale-key refusal, IPv6/MTU, ownership, contention and physical underlay interruption. The exported receipt requires a terminal completed state and all checks passing.

A real VM reboot preserves public-key identity, profile bytes, private-key permissions and the default route; both peers recover. Required evidence was mirrored/hash-checked on persistent testbox storage **before reboot**, without exporting private keys. The unmodified health timer actually fired successfully at 19:14:35 UTC on 28 December; raw D-Bus trigger/start timestamps were used for acceptance. No production VPS reboot was performed or inferred.

The client established-only UDP policy was tested with namespace-local three-second connection tracking lifetimes: idle return traffic fails without refresh and succeeds with a one-second laboratory keepalive. Production uses 25 seconds against normal longer timeouts, refreshed/reviewed before activation. This justifies keepalive for a stateful firewall without inventing a NAT requirement. Server keepalive remains zero.

Server service restart/relearning was measured at approximately **16.1 seconds** in the successful main run. The test allows bounded recovery instead of claiming instantaneous reconnection; Internet/VPS behaviour remains subject to real production acceptance.

## T01–T30 mapping

OBS means a read-only observation of current production, not a deployed VPN test. PASS laboratory does not substitute for the later production acceptance.

| ID | Candidate result | Evidence / production limit |
|---|---|---|
| T01 Oxymot HTTP | OBS PASS | 200 before/after isolation; repeat after approved deployment |
| T02 Somanos HTTP | OBS PASS | Same |
| T03 Ghost | OBS PASS | Existing /blog/ 200; no configuration/session/mail operation |
| T04 SMTP/IMAPS | OBS PASS | Trusted submission 587 and IMAPS 993, EHLO/PTR preserved; no send/deliverability claim |
| T05 SSH | OBS + LAB PASS | Existing audits over SSH; VM remains reachable across policy/service operations and reboot; KVM available per owner |
| T06 Defaults | LAB + OBS PASS | Defaults unchanged through up/down/rollback/VM reboot; both production default families compare equal |
| T07 Policy routing | LAB + OBS PASS | Existing rules unchanged; no fwmark/general routing rule added |
| T08 Address conflicts | AUDIT + LAB PASS | Proposed /32s clear of observed ranges; runtime route/schema conflict checks |
| T09 Handshake | LAB PASS | Fresh real handshakes and health in both directions, including after boot |
| T10 A→B | LAB PASS | Exact private ICMP path only |
| T11 B→A | LAB PASS | Same; initiator establishes listener endpoint |
| T12 Path | LAB PASS | Exact wg-infra host routes and outer UDP capture; production UDP path not yet activated |
| T13 Encapsulation | LAB PASS | Outer encrypted transport capture excludes known inner ICMP marker; normal protocol use, not a cryptographic security proof |
| T14 Unapproved peer | LAB PASS | Wrong public source and wrong key at approved source cannot establish a handshake |
| T15 Keys | LAB PASS | Independent normal key generation; root-only permissions; unsafe modes/overwrite refused; no private key export |
| T16 No default tunnel | LAB PASS | Broad AllowedIPs refused, original defaults/rules unchanged |
| T17 No transit | LAB PASS | Third-network/Internet attempts denied; own early forwarding fence and exact /32 routing |
| T18 Applications denied | LAB PASS | SSH/mail/Ghost/SQL/Redis/test port attempts fail; no flow exception |
| T19 Docker isolation | LAB PASS | Existing published-port positive control works; private DNAT path blocked; existing network identity retained |
| T20 Containers | LAB + OBS PASS | Sentinel identity/start preserved during VPN operations; production 12+2 containers unchanged |
| T21 IPv4/IPv6 | LAB + OBS PASS | Inet fence, IPv6 underlay diagnostic preserved, no IPv6 AllowedIPs; production v4/v6 routes/policy unchanged |
| T22 Recovery | LAB PASS | Underlay down/up and tunnel stop/start reconnect; down-state private address has no public fallback |
| T23 Independent restart | LAB PASS | Real systemd restart recovers without Docker/container lifecycle |
| T24 Persistence | LAB PASS | Actual VM reboot, unchanged public-key/profile/modes/default and healthy peers; no production reboot claim |
| T25 Rotation/revocation | LAB PASS | New key accepted; actual revoked old key refused at approved source; own-only rollback tested |
| T26 Supervision | LAB PASS | Real scheduled health execution after boot, no consumer operation |
| T27 Existing timers | OBS PASS | No existing production timer changed; MAIL collection still pending and gates deployment |
| T28 OX-LC-01 | PASS scoped | Own units/state/health only; no application/provider backup/restore/restart dependency |
| T29 Rollback | LAB PASS | Own interface/routes/table/anchor removed; defaults, Docker and prior policy preserved |
| T30 Neighbours | LAB + OBS PASS | Real sentinel/public path plus unchanged production web/mail/container/configuration baseline |

## Failures retained and scope limits

Initial harness attempts exposed tcpdump buffering and its default UID change (private artifact ownership), a deliberately flushed sender firewall not restored before the next test, and an immediate post-restart probe preceding WireGuard endpoint/session recovery. The harness now uses immediate capture under the owned isolated root, restores tested policy between scenarios and measures bounded recovery. Supplemental fixture corrections covered nft syntax and reapplying the synthetic underlay default/IPv6 address after deliberate link-down (the namespace has no network manager). An additional forwarding-counter test accounts for Docker raw-prerouting drops as well as the owned forwarding fence. The receipt exporter requires a terminal completion marker so partial runs cannot qualify the candidate. Original command logs, failed receipts and captures remain retained. No such correction changed production, loosened its filtering or bypassed protocol authentication. The final accepted runtime hash is the one above.

There is no production tunnel, key or UDP exception yet. Provider firewall state/KVM availability are confirmed by the owner, not independently exercised in the OVH console. DHCP/provider IP continuity must be rechecked. The lab tests one real Docker version and a Debian 6.12 kernel; the two actual hosts require their own post-approval kernel/firewall/UDP acceptance. Future SMTP/backups, application flow grants, PSK, IPv6 tunnel and additional peers remain out of scope.

## Reception request and custody

Receive only this source/bundle and the [production plan](INFRA-VPN-01-Production-Runbook.md). After explicit approval, production still waits for successful MAIL-07C-R scheduled observation and fresh SMTP/network baseline. No authorization is inferred from this candidate verdict. No merge, npm publication, Ox-OS migration or production reboot is performed.

Authoritative artifact run on testbox:

```text
/home/somanos/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01/
```

Exact public deployment archive: `inputs/infra-vpn-01-2fe594a.tar.gz`. The older private `inputs/candidate.tar.gz` is a historical laboratory bootstrap seed, not this received deployment archive; do not install it. Private audit/pcap/raw logs, VM recovery data and complete mirrored guest evidence remain there. After the final verified evidence mirror, the owned qualification VM was powered off gracefully; its disk and artifacts are retained and no other VM was stopped. Guest evidence root: `/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01/` in the owned VM. Required proofs are mirrored before any shutdown/reboot; private keys remain inside the owned guest disk. The canonical artifact tool is unchanged, SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`; cleanup is preview-first and required runs remain pinned/protected. No original MAIL evidence or backup was removed.
