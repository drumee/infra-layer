# Preparation evidence and retained qualification

> Latest actual Internet outcomes: [controlled trials, 2026-12-07](internet-trials-20261207.md). Gmail round-trip and authentication PASS, outbound spam placement; Yahoo TSS09 IP rejection. Verdict remains MAIL_07B_BLOCKED. This update supersedes earlier pending PTR/exchange statements below.

Authoritative host: **testbox**. Protected run:
`/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-preparation-20261205/`.
Same-path local preparation is on asohka. Files are private; no credentials,
recipient addresses or private keys belong in the repository.

| Evidence | Actual result |
| --- | --- |
| `target-audit.json`, `target-delta.json`, `target-followup.json` | SSH/sudo read-only target inventory; no deployment |
| `dns-authoritative.json` | 22 direct authoritative queries succeeded; current root records/wildcards retained |
| `target-compose-final.json` | Docker Compose parsing of proposed final UID1000 config passed; no create/start |
| `target-firewall-check.json` | `sudo nft -c -f -` exited0; rules were not applied |
| `packaging/pack.log` | npm pack reproduced existing archive:164388 bytes, SHA25631907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f |
| `github-baseline.json` | Both PRs open/unmerged/mergeable; reference candidate's nine jobs successful |
| `pilot-bundle/pilot-candidate.final.json` | 12 deployment inputs identified; final config.pilot.json selects operator UID1000; no activation receipt or public certificate minted |
| `command-5899d5c585e8424a96fb836d9bf147cf.log` on testbox | Four existing qualified images exported, native password verifier generated; no image rebuild or Internet SMTP |

Qualified-image archive:204749973 bytes, SHA256
`f702d147745f27618231aa9bda49929360cab8fb45b26e33f259ecdbc6473e17`.
Protected final bundle manifest SHA256:
`06d4150b00ce59f499787bec99193d3b627815e3d6f3ad068c98e35fa67f425f`.
Historical UID12000 render files remain as prep history; only config.pilot.json is
the proposed deployment input. TLS paths are finalized after actual public issuance;
its resulting input hashes and host receipt must be recorded before install.

## Retained, not rerun

MAIL-07AR source/evidence integrity was checked before intervention. The old run
remains pinned at `../MAIL-07AR/finalization-20261205/` on testbox. Its222 files verify
against checksum manifest SHA256
`ca7860aaea598d0380e0f1ce607eb18d23a0c00185de3b4d29fc574cb2b42c2d`.
Local102-file manifest SHA256:
`6c7b659905f983eec9a600894342170cc26c843f050d3e644f018b9d6cede786`.
See [MAIL-07AR evidence](../mail-07ar/evidence.md) and
[qualification matrix](../mail-07ar/qualification.md) for individual protocol,
security, administration and recovery observations. No payload member changes
were made by MAIL-07B preparation; exported native images and the package are
identical. This justifies retaining those observations, not calling them public
Internet passes. Both target and prior native runtime use Docker29/containerd
snapshotter; the documented26-to29 hypothesis does not apply here.

[Core reference run](https://github.com/drumee/infra-layer/actions/runs/47540580863)
has five successful jobs; [Debian reference run](https://github.com/drumee/debian/actions/runs/47540148529)
has four. Reference tests remain439 unit,24 contracts,31 security,24 Debian, with
npm audit0. No new SonarCloud/CodeQL outcome is inferred. A dossier-only child commit
may have its own hosted run; distinguish that run from these reference results.

The new artifact run stays **pinned/resumable**, pending satisfaction of the approved capacity
prerequisite; no completed Internet qualification is recorded. Canonical retention
and preview-first artifacts-cleanup are reused unchanged from Infra Layer, tool
SHA256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
No cleanup/deletion of real evidence is part of this mission.

## Approved activation admission — 2026-12-06

Owner approval is recorded on testbox in
`evidence/authorization-admission-20261206-b9a13c64-98aa-47e4-b75c-1c3ddca57604.json`.
The same receipt includes fresh read-only SSH admission output. Host is unchanged,
Docker remains29.9.2, disk has27GiB free and mail ports are still unoccupied, but
RAM remains4012281856 bytes. Result: **MAIL_07B_BLOCKED** by the approved8GiB gate.
No capacity exception, automatic resize/reboot, public installation or Internet
message is inferred from approval. The pinned run remains resumable with the
existing approval reference; no previous evidence is overwritten.

After recording this receipt, canonical verification succeeded for76 files;
checksum manifest SHA256:
`bd75e8005dcb2c8c7b51b23763f96c9ba4687685804601463365cbc29f976e4e`.
This supersedes only the waiting-for-approval resume state, not the qualified
MAIL-07AR payload or prior preparation results.

## Approved target activation — 2026-12-07

The old run above remains historical/pinned. New authoritative evidence:
**testbox:/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-activation-20261207/**.
See [actual report](activation-20261207.md) and
[deployed manifest](deployed-candidate.json). New receipts include:

- `admission.json`, `bundle-verification.json`, `deployed-candidate.json`.
- `external-protocols.results.json`:26 successful external observations.
- `incoming-filtering.results.json`:delivery, forged-result removal and GTUBE554.
- `public-dkim-dated-verification.json`:native verification of unmodified valid
  RFC5322 signed mail; earlier invalid-Date diagnostics are preserved separately.
- `post-renewal-public-tls.json`:all four endpoints match the renewed public leaf.
- `selective-recovery-run.json`, `offhost-backup-verification.json`:native coherent
  snapshot/recovery,10 sealed files/2 message timestamps, UID/GID/mode checks.
- `rollback-target-run.json`:pilot-only stop/restart, unchanged metadata/storage
  identities; queue empty, no deletion or deferred-message replay claimed.
- `monitor-v2-run.json`, target receipts:startup-grace correction after safe stop,
  stable native health, monitoring and scheduled backup/export.

Private originals and failure receipts remain private. Provider messages sent:0
at this checkpoint; owner DNS MX/PTR and actual mail/Thunderbird acceptance remain
external gates. No old qualification run, message or queue was deleted.

## Terminal resumption / corrective-source checks

See [resume-20261207.md](resume-20261207.md). New append-only observations include
`resume-audit-7f3a933e4c6d426e8aedb288ff80460f.json` and the
`corrective-checks-7c0c494ee56a4e0bba59ee4aaa93b779/` logs. The deployed archive is
unchanged; corrective PR source is not declared deployed or cloud-qualified.
A raw mail-header export was refused by automatic approval review. No such export
was performed; the receiving observation is limited to provider-level counters and
validation booleans, with no persisted sender/subject/message-ID/UID/raw headers.

Corrective commit `5fba2b667274d35a63cee4d1be66e73f65f08243` has Quality run
`47913878558` successful (five jobs) and a successful SonarCloud gate. Security,
reliability and maintainability are A; duplication1.2%; hotspots reviewed100%.
Provider receive counters in
`incoming-provider-aggregate-47ceef5a50cd48998eb9a39d7c886166.json` are zero.
No external provider message was sent; the PTR guard remains in effect.
