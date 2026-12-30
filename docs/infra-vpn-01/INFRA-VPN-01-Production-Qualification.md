# INFRA-VPN-01 — Production qualification status

## Current update — 30 December 2026

The scheduled MAIL gate has now been verified successfully: [actual timer/export/copy verification](MAIL-Timers-Verification-20261230.md). Source/copy hashes, all inner payloads, real scheduled invocations, nominal monitoring and trusted SMTP/IMAPS checks pass. The candidate and conditional authorization remain valid and unchanged.

**Current VPN status remains `INFRA_VPN_01_BLOCKED` at changed neighbour preflight, not at the former timer gate.** A refreshed audit observes 16 Oxymot containers, including three newly added CRM components marked unhealthy (server, database and Redis). Their cause/operational baseline is not qualified here. They are preserved unchanged; no CRM remediation or production VPN change was performed. Record/review this unexpected state under the instruction to suspend for uncontrolled risk before modifying networking. No new candidate approval is requested merely because time has passed.

The earlier December 28 readiness snapshot below is retained as historical evidence. Its pending-timer statement has been superseded by the verification above; it is not the current MAIL status.

## Historical checkpoint — 28 December 2026

**Verdict: `INFRA_VPN_01_BLOCKED` at the user's conditional MAIL-07C-R gate.** The exact candidate and production plan are accepted. This report records read-only readiness at 2026-12-28T20:40:34.366870+00:00; the VPN is **not deployed**. No package, key, interface, route, firewall rule, VPN unit or health timer was added to either production VPS.

## Authorization received and unchanged candidate

The owner authorizes G–I only after effective proof of a real scheduled MAIL backup, conforming new export, real scheduled off-host copy, copy integrity, nominal monitoring and preserved SMTP/IMAPS. That conditional authorization is retained. It does not expire merely because the next scheduled operation is still in the future; no repeat candidate approval is requested while the accepted bytes/plan remain unchanged.

| Item | Accepted reference |
|---|---|
| Deployment source | `2fe594a041756129aeb50baee223335c5df35d61` |
| Candidate qualification | `f0bed93` |
| Branch | `feat/infra-vpn-01` |
| Archive SHA-256 | `4bd6859e50f630897f7b49448a65f72e894c234d65c1722c1ba1666e8277bc15` |
| Runtime SHA-256 | `749179f6f6c3e43efddf5aa03b969696d43b42a9f889113958511bc2c97b0034` |

The archive was rehashed on testbox, every member verified, and its embedded runtime matched the accepted hash. The nine deployment files remain byte-identical in Git. New read-only probe/report helpers are operational evidence tools, **not a replacement candidate** and are not installed on either VPS. No branch merge, npm publication, Ox-OS integration or VPS reboot was performed. PR #52 remains draft; PR #50 is unchanged.

## Effective MAIL gate evidence

At the check, it is still **28 December 2026 UTC**, before the scheduled 29 December backup.

| Required condition | Observed evidence | Gate result |
|---|---|---|
| Real post-migration scheduled backup | Last timer trigger: **28 December 01:15:12 UTC**. Latest successful service execution: **28 December 14:12:53–14:13:23 UTC**, the previously documented manual reception run | **NOT SATISFIED** |
| New conforming scheduled export | Latest export remains `20261228T141253Z-549df09d54b749f58bc47878c7ae3a66.gpg`, created by that manual run | **PENDING**; do not relabel it as scheduled |
| Real scheduled off-host copy | Actual pull trigger/service timestamps correlate; latest recorded run started **28 December 20:01:09 UTC**, completed **20:01:57 UTC** | PASS for the copy timer; it still copies the older manual export |
| Ciphertext integrity | Source and off-host copies match SHA-256 `602c94b5c23c04ebeb073c46160204ebfca21ffced5300c1c11c3d05796eb51f`, 24,530,163 bytes, ten mailbox snapshots | PASS for the current export; not proof of the future scheduled export |
| Nominal supervision | Real monitor trigger/execution, exit 0, `critical=[]`, `warnings=[]`, no pilot stop | PASS observation |
| SMTP/IMAPS regression | External EHLO/STARTTLS and IMAPS trusted TLS/NOOP pass; public identity/certificate preserved | PASS observation |
| New scheduled payload integrity | A new source/copy pair must first exist; its encrypted bundle/inner manifests must then be checked | **PENDING** |

Raw systemd D-Bus timestamps are collected, including timer trigger, service start/end and result. The probe requires the actual trigger after the accepted migration boundary and service start close to that trigger; an active timer or a later unrelated manual service result does not pass. Export timestamps are correlated with the recorded service window. The public receipt explicitly records `real_scheduled_backup=false` and overall `pass=false`.

The prior manual export's historical restoration/integrity remains valid evidence for its own MAIL reception. It is not reused as proof that tomorrow's scheduled export exists or is conforming. No backup, restore, pull or monitoring service was manually started by this VPN preparation; no existing timer was disabled, reset, advanced or rescheduled.

Expected existing schedule:

| Event | UTC | Paris (CET) |
|---|---|---|
| Daily mail backup | 29 December 01:15 | 29 December 02:15 |
| Oxymot read-only MAIL collector | 29 December 02:10 | 29 December 03:10 |
| Testbox off-host MAIL collector | 29 December 02:12 | 29 December 03:12 |

Both existing collection timers were observed active with those next deadlines. Their future output is not assumed successful. No automatic VPN deployment is scheduled by this report.

## Refreshed independent preconditions

Both VPS were re-audited through existing authenticated SSH, without copying scripts or creating VPN artifact directories on production. Observations are retained in [the expurgated readiness receipt](production-readiness-public.json).

- Public IPv4s remain **15.235.100.230** on Oxymot/ens3 and **159.173.81.93** on Somanos/ens16. The actual route/source to the other peer still matches the approved plan. This establishes observed DHCP continuity, not an immutable provider allocation guarantee.
- Both proposed /32s are free of observed route/address conflicts; `wg-infra`, the owned nft table/anchor, UDP 51820/51821 and all new runtime/config/state/unit paths are absent/free.
- All accepted-baseline network-file hashes, container IDs/images/start times/health, Docker network inventories, IPv4/IPv6 defaults and rules, forwarding, normalized firewall policy, NSS and resolver configuration match on both hosts. There are still 12 existing Oxymot containers and two Somanos containers.
- Refreshed read-only APT simulations on both VPS propose **only wireguard-tools 1.0.20210914-3**, with zero upgrades/removals. No package was installed and the pre-existing unrelated Oxymot package updates were not applied.
- KVM availability for both VPS and an inactive provider firewall carry the owner's explicit confirmation from candidate reception. No provider console login/API test was performed by the agent. There is no new provider rule or DNS proposal.
- The primary sites and both blogs return HTTP 200 externally; SMTP submission and IMAPS use normal certificate/hostname trust. No AUTH/DATA/email was sent. No Ghost/MySQL configuration was inspected for secrets or changed.

These time-dependent checks must be refreshed **after** the MAIL gate opens and immediately before installation; they are not an authorization to skip future collision/IP/state checks.

## T01–T30 — current production reception matrix

`BASELINE PASS` means a read-only pre-installation observation, not a passed post-deployment control. `LAB QUALIFIED` refers only to the accepted isolated candidate's 52 tests/reboot/timer evidence. Pending production checks are deliberately not PASS.

| ID | Current production status | Evidence / next required observation |
|---|---|---|
| T01 Oxymot web | BASELINE PASS | External 200; repeat after deployment |
| T02 Somanos web | BASELINE PASS | Same |
| T03 Ghost | BASELINE PASS | Existing /blog/ 200; no configuration/mail action |
| T04 SMTP/IMAPS | BASELINE PASS | Trusted SMTP STARTTLS/IMAPS NOOP; no delivery claim |
| T05 SSH/rescue | BASELINE PASS, limited | SSH works to both hosts; KVM owner-confirmed, not console-tested by agent |
| T06 Default routes | BASELINE PASS | Both families match accepted baseline; repeat after actual tunnel activation |
| T07 Existing policy rules | BASELINE PASS | IPv4/IPv6 rules unchanged |
| T08 Address conflicts | PRECHECK PASS | Proposed /32s/routes/interface/ports/table/anchor/paths clear; refresh before install |
| T09 Handshake | PENDING | No production WireGuard interface/key yet |
| T10 Oxymot → Somanos | PENDING | Diagnostic ICMP only after approval condition satisfied |
| T11 Somanos → Oxymot | PENDING | Same |
| T12 Effective private path | PENDING | Capture interface/route/source/endpoint after activation |
| T13 Encrypted public transport | LAB QUALIFIED; production PENDING | No production UDP tunnel yet |
| T14 Unapproved peer | LAB QUALIFIED; production policy PENDING | Do not inject a disruptive rogue-peer scenario on production |
| T15 Private keys | PENDING | No production key generated; create separately/local only after gate |
| T16 No default tunnel route | LAB QUALIFIED; production PENDING | Existing defaults unchanged because nothing installed |
| T17 No unauthorized transit | LAB QUALIFIED; production PENDING | Inspect actual own fences/counters after activation |
| T18 No application exposure | BASELINE preserved; VPN PENDING | No new exposure added; only diagnostics to be admitted later |
| T19 Docker isolation | BASELINE PASS; VPN PENDING | Network inventory unchanged; repeat actual path/fence acceptance |
| T20 Containers | BASELINE PASS | 12+2 identities/images/start states unchanged |
| T21 IPv4/IPv6 policy | BASELINE PASS; VPN PENDING | Existing policy/defaults unchanged; no IPv6 tunnel planned |
| T22 Reconnection | LAB QUALIFIED; production PENDING | Bounded own-tunnel acceptance only; no VPS disruption |
| T23 Independent service restart | LAB QUALIFIED; production PENDING | No production own unit exists yet |
| T24 Persistence | LAB reboot qualified; production RESERVED | No full VPS reboot authorized/performed; may remain a final explicit reservation |
| T25 Rotation/revocation | LAB QUALIFIED; production identity PENDING | No production keys; preserve isolated negative-test scope |
| T26 Actual WireGuard health timer | PENDING | Must observe real trigger + correlated successful job after activation |
| T27 Existing backups/timers | Baseline preserved; MAIL gate PENDING | Real new scheduled backup still absent; enabled timers are insufficient |
| T28 Lifecycle independence | Accepted code qualified; deployment PENDING | No consumer/provider lifecycle call; inspect installed own units later |
| T29 Rollback | LAB QUALIFIED; production not needed yet | Zero system changes; retain approved own-only rollback for actual deployment |
| T30 Neighbours | BASELINE PASS | Public services and accepted state preserved; repeat after deployment |

## Controlled continuation

After the scheduled collectors have actually run, verify the following before any VPN write:

1. Correlate fresh real backup trigger, invocation start/end/result and a **new** export belonging to that invocation. Do not start a backup manually or change its calendar to manufacture proof.
2. Correlate a real off-host timer invocation with that same new filename/hash/size and its copy time. Verify source and copied ciphertext independently, then the new encrypted bundle/inner manifests using the existing authorized custodian keyring. No private key transfer or VPN backup path is introduced.
3. Confirm actual nominal monitor output and external SMTP/IMAPS. Inspect the collectors' saved receipts/journals, not only unit state; an absent/failed collector remains an unresolved prerequisite.
4. Record the successful gate and fresh SMTP baseline; recheck all current network/IP/KVM/collision/APT/package conditions. Preserve preimages for **only this operation's** files/metadata and precise nft policy identities.
5. Follow the already accepted [production runbook](INFRA-VPN-01-Production-Runbook.md): install exactly the received payload/tool package, generate each private key locally, compare/exchange only public keys, admit only transport/diagnostics and activate bounded own units. No new candidate approval is needed if the accepted bytes/plan and conditions remain unchanged.
6. Execute and replace this provisional matrix with actual production results, including the real WireGuard health-timer trigger. Keep lab-only negative/rotation/reboot evidence distinguished. Do not claim production PASS until applicable conditions/tests pass.

The new preparation snapshotter is intentionally unable to emit an install permission; it records this blocked observation only. The read-only probe initially assumed an optional registry field and failed before producing a result. Its missing-field handling was corrected, the failed output retained, and the final scheduled-backup result remains false. No production configuration was changed to obtain a result.

No new user confirmation is required merely because the scheduled evidence was not yet available at this observation. Authorization remains conditional on that evidence; any different candidate, unexpected configuration divergence or uncontrolled risk requires a new reception/decision.

## Rollback and exclusions

There is currently nothing to roll back on either VPS. Do not delete/restore unrelated networking files or clear any MAIL failure state. For the later authorized installation, use [the accepted own-only operations/rollback procedure](INFRA-VPN-01-Operations-Rollback.md): stop only the own health timer/tunnel, retain the fence until the interface is absent, then remove only the owned table/identified anchor and restore scoped preimages. Never replay a whole-machine firewall dump over Docker/SMTP policy.

The exclusions remain absolute: no VPS reboot, Ghost SMTP attachment, private SSH access, Docker subnet opening, backup transfer over the tunnel, public DNS change, global update, PR #50/#52 merge or automatic Ox-OS integration. A full production reboot is a separate authorization and is only a potential final reservation after all other applicable controls pass.

## Evidence and Git

Authoritative new preparation run on testbox:

```text
/home/somanos/artifacts/infra-layer/INFRA-VPN-01/production-20261228-01/
```

It contains refreshed private audits, source/copy/timer probes, APT simulations, external observation, candidate hash verification and the initial failed read-only probe. It is pinned/resumable and qualification/recovery protected. The accepted candidate run remains unchanged/completed/pinned at `candidate-20261228-01/`; its 52 isolated tests are not relabelled as production results.

Canonical artifact implementation remains unchanged, SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`. No cleanup deletion is performed. Keys/messages/raw sensitive networking data do not enter Git; the versioned readiness JSON contains only allowlisted observations. Operational documentation/evidence commits do not change the accepted deployment payload.
