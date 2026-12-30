# MAIL scheduled timers — verification on 30 December 2026

**Timer/export/copy/monitoring verification: PASS.** This is a read-only check, not a complete MAIL-07C-R production verdict or a VPN deployment. No mail job was started manually and no timer/calendar was modified.

## Actual scheduled operations

| Operation | UTC on 30 December | Paris (CET) | Result |
|---|---|---|---|
| Backup trigger/start | 01:15:15 | 02:15:15 | Actual timer event, correlated service invocation |
| Backup completion | 01:15:47 | 02:15:47 | Exit 0, success |
| Latest observed off-host pull trigger/start | 13:00:58 | 14:00:58 | Actual hourly timer event |
| Off-host completion | 13:01:52 | 14:01:52 | Exit 0, success |
| Latest captured monitor execution | 13:19:22 | 14:19:22 | Actual timer event, exit 0; critical/warnings empty |

Raw D-Bus timer/service timestamps are correlated, not inferred from an active unit. The encrypted export timestamp lies inside the successful scheduled backup invocation. The copy receipt corresponds to its own scheduled service invocation and the same source file/hash/size. Oneshoot services being inactive between runs is normal; their timers remain enabled/active.

The automatic collectors also actually ran on **29 December** at 02:10 UTC (Oxymot) and 02:12 UTC (testbox). Both saved receipts report successful scheduled operations; the captured backup invocation was 01:15:16–01:15:48 UTC and the captured pull 02:02:09–02:02:56 UTC. Reclaimed transient observer units are not mistaken for failed collection: their saved evidence exists and was read.

## New export and integrity

- File: `20261230T011515Z-58329107cf204acfa3ef627d99a0a353.gpg`.
- SHA-256: `6431cce74ed7ac19189309005540354ee90abb0b1f916076aa6ad27bab888649`.
- Size: **24,886,338 bytes**.
- **11** complete mailbox snapshots; count matches the current public mailbox registry projection. No previous ten-mailbox assumption was imposed.
- Source and copied ciphertext independently hash/size-match.
- Existing authorized testbox custodian keyring decrypts the copied archive successfully; no private key export.
- All outer-manifest payload hashes and **370 inner file hashes/sizes** pass. **197 message files** were checked without disclosing their contents.
- Plaintext is processed in memory; no restoration or mail service operation was performed.

This verifies the new scheduled export, rather than relabelling the earlier manual 28 December export. It does not claim an actual selective restoration of this December 30 archive; the earlier isolated restoration retains its original scope.

External checks at 13:20:56 UTC validate SMTP EHLO/STARTTLS and IMAPS NOOP with normal TLS certificate/hostname trust. Public identity remains mail.oxymot.fr, certificate DER SHA-256 `89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad`. Both sites and blogs return HTTP 200; no AUTH/DATA/email sent. Initial MX/AAAA query timeouts at the observer's local resolver succeeded on a read-only retry; no resolver or public DNS configuration was changed.

Next daily mail backup: **31 December 01:15 UTC / 02:15 Paris**. The off-host pull remains hourly and mail monitoring continues at its existing cadence.

## Consequence for the conditional VPN authorization

The **MAIL timer/export/copy/integrity/monitoring/TLS gate is now satisfied**. No additional candidate acceptance is requested. The accepted nine-file VPN payload remains unchanged and was not installed during this check.

The refreshed preflight found a separate changed neighbour baseline: Oxymot now has 16 containers versus 12 in the accepted audit. New CRM server, database and Redis containers are marked unhealthy before any VPN intervention. The new networks are 172.23/16 and 172.24/16; the audit does not establish the health alert cause. These services were left untouched. This changed/unqualified neighbour state is recorded for review before any network modification; do not describe it as a VPN-caused regression or attempt an unrelated CRM repair.

## Evidence and retention

[Expurgated machine-generated receipt](mail-timers-20261230.json).

Authoritative protected evidence on testbox:

```text
/home/somanos/artifacts/infra-layer/MAIL-07C-R/timer-verification-20261230-01/
/home/somanos/artifacts/infra-layer/INFRA-VPN-01/production-20261230-01/
```

The first run retains timer probes, decryption/hash receipts and external checks; the second retains the refreshed private network/container audits. Completed verification and pending production-preflight evidence remain pinned with qualification/recovery protection. The canonical artifact tool remains unchanged. No old evidence, backup or key was deleted. Raw private network data, messages and keys are excluded from Git.
