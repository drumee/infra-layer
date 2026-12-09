# MAIL-07C closure and operational handover

**MAIL_07C_PRODUCTION_ACTIVE_WITH_RESERVATIONS**

Development is complete for the authorized production scope. External delivery
incidents move to the [operational register](incidents.md); they do not hold development
open. The manual [Thunderbird recipe](thunderbird.md) is complete: the owner confirms all
five production checks passed on 2026-12-08.
No merge, new deployment, DNS change or provider message is performed by this closure.

## Installed candidate and traceability

| Item | Exact identity |
| --- | --- |
| Installed version | 0.1.0-alpha.7-mail07c.5, unpublished prerelease |
| Infra Layer payload | f2d6f5dc2536f8a9c5079a64f4322d948443adf3 |
| Debian installed source | b59220b9bac5e2f0ea6e465c05b64c7446087f59 |
| Production operations/documentation baseline | fba95618e0e6409a7ce1967cd8e98f42349fd422 |
| Package SHA256 | a1252edb95a984c97c2f6e40937aadd1e27eb964e58b30f639b686ba39f140fe |
| Debian archive SHA256 | 140773aa4a99629f807554aecf20d04ab6e0f219195bf45cfc2e3f399d92e2f3 |

Read-only closure verification compares all 1,027 regular files in the exact Debian
archive and all 58 locked package files against the installed tree: no mismatch.
No rebuild is required. The installed package is deliberately distinct from later
operations/closure documentation commits. The candidate manifest and source lock
retain archive, integrity and dependency provenance. Native images are unchanged.

## Consolidated results

| Capability | Actual result / retained evidence |
| --- | --- |
| Identity | mail.oxymot.fr, 15.235.100.230, matching authoritative A/PTR; SMTP identity and EHLO coherent |
| Certificate | Public SAN covers mail and pilot names; chain/name verified on mail ports; erroneous HTTPS identity certificate corrected without changing the root site certificate; owner confirms correction |
| Account | contact@oxymot.fr active for receiving, IMAP and submission; quota 1 GiB |
| Internet receiving | Actual Gmail reply retrieved in production IMAPS; trusted local SPF/DKIM/DMARC PASS |
| Thunderbird | Owner confirms all five production manual checks passed on 2026-12-08; no client version or OS inferred |
| Submission / IMAPS | Production authentication, attachment bytes and one DKIM signature pass; no protocol result is presented as a GUI recipe |
| Outgoing | Direct destination MX acceptance observed for Gmail and Drumee/Zoho; owner reports receipt in spam and SPF/DKIM/DMARC PASS for both |
| Form | Actual Oxymot HTTPS route returns 200, uses private authenticated TLS SMTP and delivers exactly one message to IMAPS; duplicate suppressed and invalid input rejected with 400 |
| Storage | Original mailbox/spool roots retained; no implicit destruction or relocation |
| Backups | Final encrypted export contains three native mailbox snapshots plus locked configuration/recovery material; outer SHA256 and every inner manifest hash verified off-host |
| Recovery | Nine-message selective recovery from the new off-host mechanism preserves bytes, folders, flags, internal dates and permissions; recovery target remains disabled |
| CI | Infra Layer baseline six successful checks including SonarCloud; Debian four successful checks. Closure documentation HEAD is checked separately before handoff |
| Security | Qualified TLS/auth, sender controls, open-relay rejection, antispam and abuse protections retained; no relaxation and no new exposure |

The recovery test used the first new-mechanism export. The final three-mailbox export
was independently decrypted and integrity-checked, not presented as another completed
three-mailbox restoration. No new full production rollback is claimed.

## Backup automation and surveillance

Local native snapshot/sealing: enabled daily timer, 02:15 Europe/Paris. Export creation
is independent of remote availability. Off-host pull on **testbox**: enabled, active,
persistent hourly timer. Closure observed a scheduled success at 13:02 UTC, after the
manual 10:17 UTC copy; the automation is not merely configured or a one-time transfer.
The ciphertext is 4,877,481 bytes with SHA256
3097b30bce2551a7e41cf0784269c1438fb2ddeca70a41060511ad31923d0bc9.

Both jobs have systemd OnFailure journal alerts. Pull rejects stale source timestamps
beyond 26 hours and verifies size/hash before reporting success. The VPS monitor checks
local sealed-export freshness; transfer success/failure and timer state are checked
on testbox. A bounded transfer-denial probe and subsequent recovery are retained.
The historical last-failure receipt predates later successful transfers; it is not
silently removed. Alerting is **local journal/systemd**, not an unimplemented email
or paging notification. An administrator must review failed units and backup receipts.
Recovery key stays on testbox. Retention and protected pruning are in operations.md.

## MX, inventory and coexistence

The sole root MX is `10 mail.oxymot.fr.` on both authoritative servers. No mail AAAA;
IPv6 SMTP/IMAP is disabled. SPF is the sole record authorizing the VPS and retaining
`include:mx.ovh.com` during transition. Dedicated selector `prod20261208` and reporting
DMARC with strict alignment are published.

Owner inventory: no historical mailbox; only contact forwarding at OVH. Therefore
no historical mailbox synchronization or complete mailbox migration is claimed.
The OVH forwarding and SPF authorization are retained pending owner retirement review;
closure does not claim independent access to the OVH forwarding control plane.
OVH MX are not used as fallback MX. Pilot account remains active; recovery account is
disabled. Local postmaster/abuse/dmarc aliases target contact. No other real address is
invented or provisioned. Old form relay/configuration is retained for rollback but is
absent from the qualified nominal contact-form path.

## Transfer and remaining owner actions

- Thunderbird acceptance is complete by owner attestation; no repeated trial is required.
- Authorize the separately documented [merge sequence](merge-readiness.md) when desired.
- Submit the [copy-ready Yahoo request](yahoo-request.md) personally; no ticket or retry
  was made by the agent. Delivery incidents remain operational work, not development gates.
- Review journal alerts/backup receipts and encrypted-backup capacity routinely.
- Retire OVH forwarding/transitional authorization and pilot access only after an
  explicit operational decision; no automatic removal is part of closure.

Authoritative pinned evidence: **testbox**
`/home/somanos/artifacts/infra-layer/MAIL-07C/production-20261208/`.
The VPS private execution root is retained in place; only bounded public/aggregate
receipts are exported. No new general qualification phase or evidence root is created.
