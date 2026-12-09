# MAIL-07B — pilot activation dossier

> Latest actual Internet outcomes: [controlled trials, 2026-12-07](internet-trials-20261207.md). Gmail round-trip and authentication PASS, outbound spam placement; Yahoo TSS09 IP rejection. Verdict remains MAIL_07B_BLOCKED. This update supersedes earlier pending PTR/exchange statements below.

**Pilot installed on 2026-12-07 under the existing owner authorization.**
The VPS upgrade provides8134717440 bytes usable RAM (8GB class), with over6GB
available during admission. The earlier threshold8589934592 confused nominal GB
with GiB; the corrected admission is8GB total and4GB available before startup,
with the existing3520MiB mail caps and3072MiB pre-existing container caps retained.
No further provider resize is requested.

The six-role service is active behind its owned firewall, public TLS is valid,
renewal and guarded restart were exercised, and SMTP/IMAPS external tests pass.
**MAIL_07B_BLOCKED** remains the overall completion verdict while matching PTR,
actual Gmail/Yahoo receipt/headers/classification and owner Thunderbird acceptance
are pending. No Internet-provider message has been sent yet. See the
[actual activation report](activation-20261207.md) and
[terminal resumption](resume-20261207.md) for precise per-area results.

| Area | Current observed state |
| --- | --- |
| Public SMTP reception | Public25 externally reachable, controlled synthetic message delivered through Rspamd; forged results removed; GTUBE554; pilot MX now published; provider-origin receipt pending |
| Direct SMTP emission | TCP25 connections to Gmail/Yahoo MX succeeded without MAIL/DATA; provider-message delivery pending PTR |
| SMTP Submission |465/587 authenticated self-delivery, invalid/no-auth refusal and sender enforcement pass |
| IMAPS |993 public TLS/login/read/attachments/folders/flags pass; source/recovery restore metadata match |
| Public exposure security | Open relay denied; private/admin/POP/plain IMAP ports unreachable externally; no public IPv6 mail |
| Gmail/Yahoo deliverability | Controlled accounts supplied privately; real receipt/classification/headers pending |
| Outlook/Hotmail | No controlled recipient supplied; not tested |
| Thunderbird | Server parameters ready; actual owner GUI acceptance pending |
| Operations/rollback | Monitor, daily native backup, coherent off-host snapshot, recovery restore and pilot-only stop/restart exercised; unattended off-host pull still manual |

## Candidate and scope

- Core: `61446b0b3e833281752e93309bd138e2d4d7ac16`, including payload commit
  `b09322f9712a8d94c35d0883c42d2ef3fe3a3f7f`.
- Debian: `7f3a980f66b3592b9ecd7e8f1afa7334c8e49a58`.
- Package: `0.1.0-alpha.7-mail07ar.1`, SHA256
  `31907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f`.
- [Infra Layer PR45](https://github.com/drumee/infra-layer/pull/45) and
  [Debian PR20](https://github.com/drumee/debian/pull/20) are mutually compatible,
  unmerged and mergeable against their existing MAIL-06 feature bases. Their
  existing-base stacking is preserved; no retarget or merge is implied.
- Qualified components/images are reused. The prior Docker29 runtime evidence,
  packaging,439 unit/24 contract/31 security/24 Debian tests and9 hosted checks
  are retained, not replayed as a new laboratory campaign.

Target is confirmed by the owner: `debian@oxymot.fr`, host `vps-c5f4cd75`,
public IPv4 `15.235.100.230`. The selected pilot is deliberately isolated:
`mail-pilot.oxymot.fr`, mailbox `test@pilot.oxymot.fr`. The baseline wildcard synthesized both IPv4 and IPv6. The owner has now added
an explicit A for mail-pilot; authoritative AAAA is NODATA. This avoids publishing
unqualified IPv6 mail and leaves `mail.oxymot.fr` alone.
Existing root MX remain OVH; no existing mailbox, SMTP provider or application
relay is switched. The installed form relay still uses `mail.drumee.com:587`.

## Prepared deliverables

- [Preparation proofs and retained checks](evidence.md).
- [Deployed candidate and operational file hashes](deployed-candidate.json).
- [Candidate manifest](candidate-manifest.json) and protected complete bundle.
- [Read-only target audit and compatibility delta](target-audit.md).
- [Network, DNS, provider and capacity gates](network-dns.md).
- [Exact proposed zone records](pilot.zone.proposed), [firewall](firewall.proposed.nft)
  and [ACME-only vhost](nginx-acme.proposed.conf).
- [Installation/TLS procedure](installation.md), [operations](operations.md),
  [rollback](rollback.md), [Internet matrix](internet-qualification.md).
- [Thunderbird settings and owner acceptance](thunderbird.md).
- [One consolidated authorization request](activation-request.md).

Authoritative activation evidence is on testbox:
`/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-activation-20261207/`.
The original protected bundle/preparation remains in sibling
`pilot-preparation-20261205/`; MAIL-07AR is unchanged. Same-path controller evidence
is on asohka. Private keys, verifiers, passwords, recipient addresses and raw output
are excluded from Git. The approved pilot is installed; A and authentication TXT
records are published by the owner. No provider message, provider removal,
existing-account migration, application/main-MX cutover or PR merge has occurred.

The corrective source commit `5fba2b6` passed all five hosted Quality jobs and
SonarCloud (A/A/A,1.2% new duplication,100% hotspots reviewed). This source is not
deployed; the approved on-host archive and Debian lock remain unchanged. See
[resumption details](resume-20261207.md).
