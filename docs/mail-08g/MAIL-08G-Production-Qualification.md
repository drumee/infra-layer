# MAIL-08G — Production reception matrix

Status: **G1 COMPLETE WITH BLOCKERS; G2/G3 NOT EXECUTED**. No production PASS.
The accepted laboratory candidate has not been installed. G1 proofs must not be
reported as new-runtime production reception. No production mutations were made.

| ID | Control | G1 result / evidence | G3 reception |
|---|---|---|---|
| T01 | Exact capsule/source | PASS; candidate-integrity.json, 40 members | Recheck before installation |
| T02 | Exact SDK acquisition/integrity | PASS existing 58 members; candidate 58 checked off-host | PENDING formal acquisition |
| T03 | Host identity/authorization | PASS current approved binding | PENDING unchanged native guard acceptance |
| T04 | Administrative schema/revisions | PASS schema 0, 28/28, integrity true | PENDING schema 2 migration |
| T05 | Administrative pending operations | PASS none, no fence | PENDING final native consistency |
| T06 | Existing receiving identities | PASS inventory: 11 live mailboxes, 6 aliases | PENDING authenticated account tests |
| T07 | Existing SMTP identities | PASS inventory: enabled oxymot-contact | PENDING authenticated account tests |
| T08 | Queue preservation | PASS baseline count 0 | PENDING before/after continuity |
| T09 | Independent program release | PASS staged on testbox only | PENDING production staging/acquisition |
| T10 | Operation entry points | PASS inventoried with hashes | BLOCKED exact operational integration qualification |
| T11 | Runtime image/service compatibility | PASS current six roles nominal | BLOCKED six-role maintenance/recovery qualification |
| T12 | Native runtime/schema changes | NOT RUN | PENDING explicit plan approval |
| T13 | Sender-only domain/DKIM | NOT CREATED | PENDING approved G2 |
| T14 | Disabled application and quotas | NOT CREATED | PENDING disabled identity verification |
| T15 | Native authorization/SDK refusal guards | PASS hashes/bindings retained; no bypass | PENDING new-runtime reception; lab negatives remain lab |
| T16 | SMTP public availability/TLS | PASS STARTTLS/NOOP, no AUTH/DATA | PENDING post-change and authenticated checks |
| T17 | IMAPS public availability/TLS | PASS unauthenticated NOOP | PENDING post-change and authenticated checks |
| T18 | Encrypted scheduled backup | PASS actual 01:15 invocation, verified ciphertext | PENDING new authority backup |
| T19 | Scheduled off-server copy | PASS actual 08:02 invocation and matching receipt | PENDING post-change scheduled copy |
| T20 | Backup integrity/selective restore | PASS 11 snapshots/395 files; actual 45-message dsync | PENDING new backup restore |
| T21 | Full state rollback/recovery | BLOCKED mount contract and export coverage gap | BLOCKED |
| T22 | Historical backup compatibility | PASS current old-reader selective restoration | PENDING new reader/historical plus complete recovery |
| T23 | MAIL monitor | PASS actual successful scheduled invocation | BLOCKED maintenance coordination qualification |
| T24 | Backup timer scheduling | PASS actual invocation/result, not manual execution | PENDING new runtime scheduled result |
| T25 | WireGuard health/timers | PASS both peers, actual invocations | PENDING post-change non-regression |
| T26 | HTTP/neighbors | PASS four site/blog HEAD 200; container inventory | PENDING post-change comparison |
| T27 | Resources | PASS 4 CPU, ~5.5 GiB available, ~50.9 GiB disk free | PENDING actual maintenance consumption |
| T28 | Public DNS and SMTP identity | PASS read-only inventory; no changes | PENDING unchanged identity checks |
| T29 | OX-LC-01 independence | PASS no consumer operation triggered MAIL lifecycle | PENDING provider-only approved maintenance evidence |
| T30 | Rollback / post-backup mail | BLOCKED full recovery and exact old-reader path | BLOCKED, never overwrite later mail |

Evidence: [baseline](evidence/baseline.json), [entry points](evidence/entrypoints.json),
[candidate](evidence/candidate-integrity.json), [selective restore](evidence/backup-integrity-and-selective-restore.json),
[external checks and actual copy](evidence/external-dns-and-copy.json),
[peer health](evidence/peer-readonly.json).

Private raw output, source ownership checks, failure/retry logs and protected mail
remain under the pinned testbox run identified in the preparation report. No reboot
was performed: boot persistence is not received. No SMTP delivery, reply mailbox
receipt, new DKIM DNS value or new identity activation is claimed. The unrelated
pre-existing oxymot-v2-pull failure is recorded, not silently reset.

Close G3 only after a received executable plan is explicitly approved and all
required new-runtime observations, complete recovery and actual scheduled timers
are proven. This G1 report is not an authorization descriptor.
