# MAIL-08 — Integrated multidomain SMTP candidate qualification

Verdict: **`MAIL_08_MULTIDOMAIN_SMTP_CANDIDATE_QUALIFIED`**.

This is isolated candidate reception, not a production deployment verdict. No
production MAIL/Ghost/VPN installation, DNS, hostname, certificate, timer or queue
was modified. No Internet email was sent. No npm publication, PR #50/#52 merge or
Ox-OS transfer took place. A separate exact-candidate reception/production approval
is mandatory before installation or real delivery tests.

## Exact tested components and delivery states

| Component | Reference | State |
|---|---|---|
| SDK source | `f77b1791c97727a3c8dcaa805107df60d3d98b65` | Committed; native code unchanged by subsequent qualification commits |
| SDK package | `0.1.0-alpha.8-mail08.2` | Formally packed complete local archive; unpublished |
| SDK archive SHA-256 | `220057a2a7df22af217670ac95ae6c5038b0175ee3ba430dc573dce29940f8e1` | Verified before isolated acquisition; exact closed 58-member receipt |
| Producer tested source | `022e4903f56bf96ce6bd7cc06025f474b0526710` | Fresh immutable release 07; earlier equivalent runtime tests at `d1681bf` |
| Private byte transport | `4a348886a2d283fbf0b590a5408298d98c0bd2ab` | Reused unchanged connector/loopback/VPN runtime; no standalone provider overlay |
| Installation | Native qualification VM only | Complete new SDK consumer; old 58-member snapshot and reader preserved |
| Publication / production installation | None | Not authorized by this lot |

The delivery receipt alongside the deterministic handoff records the qualification
commit, exact source-distribution/capsule hashes and every included member. Any
producer documentation-only follow-up is distinguished from the tested source;
the tested core files must remain byte-identical. The existing `create-mailbox`
helper from reference branch commit `b87a10e` is also retained unchanged, with its
six sequencing tests, rather than omitted by the new source release. An archive, source commit, qualified
candidate, published package and installed production version are separate states.

## Received source capsule

- Qualification/build source: `68aff9b0e893091ec9a5c36d5247f66e0035b154`.
- Producer delivered source: `71b5b15a016f65f72376a0f5f1f70c7f0abefe93`.
  Its tested core matches `022e490` exactly; the unchanged existing helper from
  `b87a10e` is retained and passes its six tests.
- Archive: `mail08-candidate-68aff9b0e893.tar.gz`, 407745 bytes.
- SHA-256: `23b81dca80a68ca9bd153ed741d8b44b67d171094f8e63fb8304795da8af273a`.
- Two independent builds produce identical bytes. Fresh isolated extraction,
  complete offline SDK acquisition, all 58 member checks, six profile tests and
  six preserved-helper tests pass from this exact archive.
- [Delivery inventory](evidence/delivery.json) and
  [exact capsule reception](evidence/candidate-reception.json) are versioned;
  the earlier archive with the missing shared renderer schema is not received.
  Later receipt/documentation commits do not replace the exact capsule above.
- The retained actual reset MIME independently confirms approved From, aligned
  Return-Path and `d=somanos.com`; see [alignment receipt](evidence/ghost-alignment.json).

## Environment and evidence

Authoritative protected evidence is retained on **testbox** at:

`/home/somanos/artifacts/infra-layer/MAIL-08/candidate-20261230-01/`

The earlier MAIL-08A run remains at its original identity, not moved or overwritten.
The integrated guest uses the matching path under `/home/lab/artifacts/`; its disk
belongs to the existing owned `mail07cr-identity-vm`. Canonical artifact tooling is
pinned at SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
The run remains pinned, qualification-required and backup-required. Protected live
work is excluded from content hashing, explicitly retained rather than deleted.
Raw private inputs, ciphertexts, clear fixture checkpoints, keys and messages are
not Git deliverables. Public receipts contain only aggregate checks and hashes.

The VM has 1536 MiB/2 vCPU and dedicated disposable ext4 images. Twenty pre-existing
neighbor containers, including stopped earlier fixtures, retain exact IDs/images/start
times. New MAIL-08 networks are internal with no host publications. Actual kernel
WireGuard joins two owned namespaces with exact `10.200.0.1/32` and `.2/32` peers;
these are laboratory namespaces, not claims about a new production deployment.
No default-route, forwarding or Docker-subnet expansion is introduced.
The final [neighbor-state check](evidence/neighbor-state.json) confirms eight active
healthy neighbors and twelve fixtures already stopped by the earlier IR closure;
"paused" in that earlier lot status does not mean Docker `Paused=true`.

## Integrated candidate matrix

| ID | Control | Verdict and evidence |
|---|---|---|
| M08-01 | Functional receiving/sending/mixed domain and identity separation | PASS — contract; model tests; `administration.json` |
| M08-02 | Original authority/inode, eleven mailboxes and two receiving domains | PASS — `legacy-admin.json`, migration/admin and rollback receipts |
| M08-03 | No fictitious mailbox or receiving authorization for somanos.com | PASS — actual native registry/configuration inspection |
| M08-04 | Explicit versioned transactional schema migration | PASS — 12 migration tests and real in-place CLI migration |
| M08-05 | Migration faults, rollback preconditions, unknown versions and audit | PASS — migration tests; live down/up and reserved identities |
| M08-06 | Desired/applied, operation IDs, relational/native coherence | PASS — admin/status, daily and restored-authority checks |
| M08-07 | Formal complete SDK acquisition | PASS — clean release acquisition receipts and source lock |
| M08-08 | Corrupt/extra/linked SDK or archive refusal | PASS — six producer profile tests; original consumer preserved |
| M08-09 | Native host/storage/authorization guards retained | PASS — 454 SDK tests; no guard or old installed receipt bypass |
| M08-10 | Exact envelope/header grants and domain isolation | PASS — actual SMTP rejects Oxymot/arbitrary/header impersonation |
| M08-11 | No anonymous relay and no plaintext AUTH | PASS — actual negative SMTP probes |
| M08-12 | Mandatory trusted STARTTLS/name validation | PASS — trusted actual Ghost transport; wrong-name/untrusted negative probes |
| M08-13 | Independent minute/recipient limits | PASS — actual SMTP; partial RCPT refusal handled explicitly |
| M08-14 | Distinct daily cap and independent-account delivery | PASS — daily cap 2 under minute cap 10; other account still delivers |
| M08-15 | Native credential rotation and revocation | PASS — old credential and revoked account refused; replacement accepted |
| M08-16 | Multidomain DKIM | PASS — native cryptographic verification for oxymot.fr, pilot.oxymot.fr and somanos.com |
| M08-17 | Actual Ghost transaction and reset email | PASS — Ghost 6.85.1 API trigger, received MIME with actual reset URL and valid DKIM |
| M08-18 | SMTP/IMAPS receiving non-regression | PASS — old accounts deliver; actual old/new mail read after restoration/rollback |
| M08-19 | Real native/config commit interruption and explicit reconciliation | PASS — catalog child killed after native commit; observer refuses; exact journal recovers |
| M08-20 | Six catalog interruption stages and idempotent replay | PASS — unit tests, including receipt/barrier cleanup and foreign-barrier refusal |
| M08-21 | Concurrent administration and request intent fences | PASS — one non-no-op CAS winner; stale/altered request refused |
| M08-22 | Supervision of catalog/revision state and failures | PASS — coherent authority and expected expiry/auth/rate alerts; counters not reset to fake green |
| M08-23 | Real encrypted backup and verified off-VM copy | PASS — historical, schema-2 and post-restore ciphertext/decryption/payload receipts |
| M08-24 | Real schema-2 restoration on distinct storage | PASS — native verified-held/release, SQLite integrity, credentials and consumed daily quota preserved |
| M08-25 | Historical source-locked recovery | PASS — exact old reader/SDK, real old message read on distinct ext4 target |
| M08-26 | Normal backup/source-resume after restoration | PASS — new postrestore checkpoint, encryption, native resume and off-VM verification |
| M08-27 | WireGuard/connector isolation and fail-closed outage | PASS — 25 actual isolation checks and 12 policy tests; no SSH/general forwarding/NAT grant |
| M08-28 | OX-LC-01 application/provider independence | PASS — hot operations and Ghost startup/shutdown preserve provider lifetimes; owner cold phases explicit |
| M08-29 | Functional operation rollback with data/history preservation | PASS — CLI retirement/down/up, same DB inode, all old identities/mail plus reset email retained |
| M08-30 | Neighbors/resources/final SDK seal/scoped lab shutdown | PASS — no owned application OOM, 58 members exact, neighbors/default/forwarding preserved; owned runtime stopped |

Test summaries are **454/454 SDK tests**, **341/341 producer suite controls**,
**6/6 acquisition/profile tests**, **12/12 transport policy tests**, plus the actual
SMTP/DKIM/IMAPS/Ghost, interruption, concurrency, backup/restoration and rollback
receipts. Counts describe different suites; they are not added into a misleading
single total. No skipped required candidate control is relabeled PASS.

## Relationship to KA-BLOG-01I T01–T30

| Original controls | Candidate evidence / remaining production gate |
|---|---|
| T01–T03 public sites/existing production SMTP | Production not changed; fresh public reception belongs to the later authorized rollout |
| T04–T06 private path/exposure/resolution | Actual kernel tunnel, fixed loopback/UDS peers, no DNS/public fallback and isolated Docker path pass |
| T07–T12 auth, anonymous/TLS/certificate/sender refusals | Actual laboratory positive/negative controls pass |
| T13–T14 DKIM | Three domains and the actual Ghost reset message cryptographically verify |
| T15–T17 SPF/DMARC/alignment | Actual From/envelope/DKIM domain alignment passes; public SPF/DMARC DNS and real-receiver evaluation remain future gates |
| T18–T20 quota/Ghost/reset | Actual quota/transaction/reset-email transport passes; interactive choice of a new Ghost password is outside this MAIL transport candidate |
| T21–T24 Gmail/Outlook/Yahoo/Zoho delivery | NOT RUN by design: no Internet mail; no inbox classification, real SPF/DMARC header or delay claim |
| T25–T26 trace/errors/queues | Native IDs/journals, retained failures, preserved held queues, explicit recovery and observed negative-test alerts |
| T27 persistence | Independent container/connector restarts, recreated native roles, backup/restore and counter persistence pass; no full VM/VPS reboot claim |
| T28–T30 neighbors/revocation/rollback | Actual independent revocation, twenty neighbors and functional/storage/transport rollback pass |

## Corrections and retained failed attempts

Two product corrections were required by integrated evidence: released recovery
fences are accepted only with their exact existing device/inode binding (SDK `.2`),
and replay finishes its own interrupted catalog receipt/barrier cleanup durably
(producer). Original/active/divergent fences and foreign barriers still refuse.
Acquisition now creates private fresh stages under umask 077 with a private offline
npm cache and no-replace promotion. Whole SDK receipts remain formally generated.

Harness failures are retained and distinguished: SSH directory/test umasks, missing
`/usr/sbin` PATH for mkfs, a bundle without symbolic HEAD, malformed fixture Message-ID/
missing Date, partial-recipient return semantics, a no-op concurrency participant,
loop-device identity reuse, a missing shared renderer schema in the first scoped
archive, and older assumed Ghost reset URL/MIME formatting. Ghost
6.85.1 uses `/blog/ghost/reset/...`; the final private observer decodes MIME and
verifies that actual reset message. No reset token or message body is published.
A retained source-resume refusal after the historical source remount was handled by
fenced forward replacement restoration, not by clearing its journal. The subsequent
normal post-restore backup/resume cycle passes independently.

## Limits and reception conditions

- Ghost is the exact 6.85.1 pinned image. The intended MySQL 8.4 Oracle Linux image
  cannot run on the VM's emulated CPU (`x86-64-v2` requirement). The actual Ghost test
  therefore uses the official MySQL **8.0.44 Debian** variant, preserved by digest.
  [Ghost documents MySQL 8 support](https://docs.ghost.org/faq/supported-databases).
  This is a MAIL transaction test, not qualification or recommendation to replace
  production MySQL 8.4. Re-test the actual production image combination at rollout.
- The synthetic 30-day TLS leaf deliberately raises the 30-day warning. Negative
  AUTH/quota probes also raise their expected monitored counters. No counter,
  supervisor or timer was disabled/reset to obtain a healthy flag.
- Full machine reboot, actual production timer triggers, real DNS/SPF/DMARC and inbox
  deliverability are not claimed. Reply reception for contact@somanos.com still
  needs confirmation. No laboratory private key or CA is suitable for production.
- Functional rollback retains tombstones/audit; it cannot silently recycle retired
  domain/key identities. Exact historical code recovery uses its matching retained
  reader/checkpoint, preserving all newer mail/queue data until reconciliation.
- Future Ox-OS reuse requires a separate integration/licensing decision; no code
  transfer or assumed redistribution right is included.

Receive the exact deterministic handoff/receipt and its hashes before authorizing
any production intervention. Follow `MAIL-08-Production-Runbook.md`; no installer is
executed automatically by this candidate.
