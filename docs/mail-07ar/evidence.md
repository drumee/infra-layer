# Evidence and reproducibility

Authoritative native execution host: **testbox**.

```
/home/somanos/artifacts/infra-layer/MAIL-07AR/finalization-20261205/
```

Local validation host: **asohka**, same run path. Source archives, manifests,
command receipts, failures, incremental operation journals and synthetic durable
resources are retained privately. The previous MAIL-07A directory was verified
again:28 files, checksums-manifest SHA256
`226c86bb39b20f7f223a4ae418de7772593722f3d5faf57a6d14a684aa3b45f0`.
Nothing in that older directory was promoted from failed/interrupted to passed.

[proof-index.json](proof-index.json) contains sanitized log references, SHA256 and
individual observation names. Its authoritative protected original is
`evidence/proof-index.json` under the run root. Raw payloads, mail bodies, reset
links, credentials, verifiers and approval/machine identifiers are not committed.

| Code | Evidence scope |
| --- | --- |
| N | Actual loopback publications, TLS, closed ports, relay/source/grant/isolation refusal checks |
| R | Final DNS/SPF/DKIM/DMARC/GTUBE/spoof/filter-outage matrix and actual Redis operations |
| U | Parallel SMTP/IMAP invalid authentication, same-IP account isolation and restriction expiry |
| DOM | Dynamic domain/key lifecycle; only successful domain observations from the command that later encountered the first restore failure |
| ADM | Connected-account disable/reactivation, unaffected users and distinct verified cold purge |
| ADM_ROTATE | Successful CLI/password/isolation observations from a command whose later supplementary filter assertion failed |
| G / G_READ | Actual Ghost reset API response and its received IMAPS message; the latter is individually scoped within the same partially failed command |
| RB | Invalid candidate refused, guarded configuration rollback, storage and protocol recovery |
| TLS | Real renewal, native endpoint probes, updated secret references and post-renewal code maintenance |
| BK | Native selective backup, original/recovery restore and message/folder/flag/date comparison |
| BK_INTEGRITY | Archive/lock folder sealed, deliberately corrupted synthetic snapshot refused, intact snapshot restored and read |
| P |6000-message backup/inventory, final restore,465/587 controlled-MX and IMAPS delivery, native DKIM, received-data persistence |
| S | Final syntax/configuration equivalence, queue state, complete service-log and actual-fixture-secret/package scans |
| UPGRADE | Previously accepted queue ID retained and original message delivered once after runtime replacement |
| H | Prior `docs/mail-07a/native-summary.json`, qualification matrix and verified private MAIL-07A evidence |

The final native/package candidate is
`evidence/professional13/drumee-infra-layer-0.1.0-alpha.7-mail07ar.1.tgz`, SHA256:

```
31907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f
```

Intermediate immutable archives preserve corrective work within this execution;
they are not separate releases or repeated full-infrastructure qualifications.
The receiving proof configuration was compared bytewise with the later package's
rendered configuration. Subsequent packaged changes affect selective inventory
safety/transfer bounds and are covered by fresh backup/restore/corruption tests.
Unchanged native images, signing path and applicable prior mailbox/quota evidence
are reused explicitly in the matrix.

Controlled networks:10.245.57/24 for the earlier receiving fixture,
10.246.57/24 for administrative operations and real Ghost,10.248.57/24 for the
production network profile on loopback. A dedicated DOCKER-USER rule blocks egress
from the latter outside its own subnet. Its SMTP recipient is the controlled
MX10.248.57.54; no Internet SMTP destination was used. IPv6/public DNS/production
firewall were not activated. Internal-network compose declarations were not
mistaken for actual host publications: Docker suppresses those, so a separate
loopback observation uses the real production network profile behind the fence.

## Checks and retained failures

Final local pipeline receipt:
`evidence/command-28cba4e64ec944a89212a95245ef7304.log` —439 unit tests,
24 contracts, lint0 errors/0 new findings with23 existing warnings, npm audit0
vulnerabilities, packed consumer pass. Security-evidence suite:
`evidence/command-13d04275a53e4ae7904fd554fe3d13b5.log` —31 tests pass.
The first local security attempt inherited the artifact executor's private umask;
its foreign-UID fixture required0755 and failed setup. The repeat uses ordinary
022 only for disposable test fixtures, while the authoritative artifact run/logs
remain private. No test assertion or security threshold was weakened.

Debian final profile/admin receipt is retained alongside the other local checks:
5 closed-package/profile tests and19 administrative model/password/storage tests.
A unittest discovery attempt found0 files because of dotted test filenames and is
not counted; the explicit per-file execution supplies the19 real tests.

Other retained failures include Rspamd reporting syntax, native IP-penalty
collateral blocking, malformed Dovecot configuration, exact550 versus valid554
fixture expectation, stderr log collection, first reverse-dsync INBOX identity
mismatch, incomplete controlled DNS, cache-name resolution and protected transfer
file modes. Final tests address the corresponding corrections. The late integrity
review narrowed transient-file exclusions so an ordinary IMAP child folder named
`lock` cannot disappear from the integrity inventory. A separate new synthetic
snapshot was corrupted to prove refusal; required good snapshots remain intact.

Hosted exact-head results and commit references are read back on
[PR45](https://github.com/drumee/infra-layer/pull/45). No result is inferred for an
unconfigured/nonreturned SonarCloud or CodeQL check. Existing workflows and quality
thresholds are preserved.

## Reproduction and retention

Use the canonical artifact executor and the pinned immutable package/source
receipts. Qualification scripts in `tooling/mail07ar-*.py` require the retained
run/fixtures and explicit source selection. They refuse completed actions instead
of blindly resubmitting accepted messages. `mail07ar-stage.py` creates distinct
archives; `mail07ar-operations.py` records incremental receipts; the public-profile
fixture requires the dedicated egress fence before startup. The Ghost observer is
reused from the prior MAIL-04 fixture. Do not copy fixture credentials or approvals
to production, overwrite a prior archive, move live storage or remove recovery
journals to force progress.

Both runs are pinned and required qualification evidence. Canonical artifact tool
source SHA256:
`9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
The implementation remains `tooling/artifacts.py` and `tooling/artifacts-cleanup`;
no consumer cleanup fork was introduced. Use its preview by default. Unpinning or
changing per-project/lot retention is a separate operator decision; expired runs
are eligible only when their valid completed manifest, qualification and backup
requirements permit deletion. Never delete this evidence with an age-based shell
job. See the [canonical artifact policy](../qualification-artifacts.md) for
pin/unpin/retention commands. Keep
required resume state, backups and owned durable resources on testbox.
