# Actual pilot activation — 2026-12-07

> Latest actual Internet outcomes: [controlled trials, 2026-12-07](internet-trials-20261207.md). Gmail round-trip and authentication PASS, outbound spam placement; Yahoo TSS09 IP rejection. Verdict remains MAIL_07B_BLOCKED. This update supersedes earlier pending PTR/exchange statements below.

The owner approved the consolidated scope on2026-12-06, reference
`b9a13c64-98aa-47e4-b75c-1c3ddca57604`. After the owner-reported VPS upgrade,
read-only admission confirmed the same host/IP, Debian13.8, Docker29.9.2, ext4,
60GiB free disk and five pre-existing healthy containers. Usable RAM is8134717440
bytes. The intended8GB-class upgrade is sufficient with the existing fixed limits;
the previous literal8GiB threshold was a unit error, corrected explicitly rather
than requesting another resize.

## Installed candidate

Core package0.1.0-alpha.7-mail07ar.1 remains byte-identical to the approved archive
SHA25631907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f,
source61446b0 (payloadb09322f), Debian7f3a980. All12 protected bundle inputs and
four loaded image IDs matched before install. No image rebuild/pull or registry
fallback was used. The existing debian UID1000 was added to Docker; a fresh session
and a real host/machine/Docker/ext4-device/inode-bound production receipt were used.
The receipt and secrets are private. No merge or application/provider cutover.

Only `/srv/infra-mail-pilot`, `/srv/infra-mail-pilot-backups`, isolated staging,
`/opt/infra-mail-pilot/debian`, the new pilot units/hooks and challenge-only Nginx
vhost were added. Existing main MX, web certificate, Ghost, database and form SMTP
relay remain unchanged. The new edge is10.77.7/24; only IPv4 ports25/465/587/993
are published.1587 remains private; no administration/scanner/cache endpoint is
published. The owned firewall checks Docker forwarding original destinations and
the existing host input drop policy. Stop closes the grant and leaves a deny fence
until controlled re-admission. Boot uses the qualified guarded profile, not Docker
autorestart. Reviewable installed scripts/units are in [pilot/](pilot/).

## Actual observations

| Area | Observation | Result |
| --- | --- | --- |
| Native service | Six roles running; doctor healthy, no alerts | PASS_NEW |
| Internet connectivity | External25/465/587/993, STARTTLS25/587 | PASS_NEW |
| Public TLS | Name/public trust verified; one forced renewal; all four endpoints serve renewed leaf with TLS1.3 | PASS_NEW |
| Submission |465 and587 authenticated self-delivery; no-auth/invalid-auth/unauthorized sender refused; no usable plaintext AUTH | PASS_NEW |
| IMAPS | Valid/invalid login, messages, attachment digests, folders and flags | PASS_NEW |
| Isolation | Open relay and unknown local recipient refused;13 private/admin/closed ports inaccessible externally | PASS_NEW |
| Filtering | Synthetic external-MTA delivery, local Authentication-Results; forged result removed; GTUBE554 | PASS_NEW |
| DKIM | One signature; RFC5322 message with Date verifies through native OpenDKIM against public selector | PASS_NEW |
| Direct-MX capability | Gmail and Yahoo MX TCP25 banner obtained; no MAIL/DATA sent | PARTIAL — connectivity only |
| Backup/restore | Coherent native dsync snapshot, disabled recovery target; metadata equal;10 sealed files/2 internal dates and UID/GID/modes verified off-host | PASS_NEW |
| Rollback | Owned firewall stop propagated to only pilot; messages/queue-root identities retained; guarded restart healthy | PASS_NEW, queue empty in this exercise |
| DNS | A plus SPF/DKIM/DMARC visible; AAAA NODATA; root MX unchanged | PARTIAL — pilot MX/PTR pending |
| Gmail/Yahoo placement/authentication | No provider message or owner receipt evidence yet | BLOCKED pending DNS and controlled exchange |
| Thunderbird | Configuration ready, no actual GUI run by agent | PARTIAL — owner recipe required |

New native observations complement unchanged MAIL-07AR tests; they are not a new
full laboratory campaign. Do not equate transport acceptance or TCP banners with
provider delivery, Inbox classification or DMARC pass at the recipient.

## Corrections and retained failures

- Four SDK symlinks are relative and remain inside the pinned extracted tree;
  the first over-strict extraction refused them. Data-filter extraction was used
  after validating their destinations.
- SSH umask0002 left group-writable npm files. The consumer correctly refused
  them; write permission for group/other was removed only on the new SDK, then
  every pinned member was reverified. No guard was bypassed. Use umask0077.
- The first TLS hook ran before config copy. Public issuance succeeded; the hook
  was rerun after final configuration, without another initial issuance.
- The first monitor treated native health `starting` as a fault during rollback,
  safely stopping only the pilot. It now permits at most120s since container start
  for health convergence; stopped/paused/OOM states remain immediate failures.
  Stable monitor and native service checks passed after correction.
- Initial synthetic self-messages omitted the RFC5322 Date field; OpenDKIM's
  verifier rejected their syntax. A fresh compliant message with Date was signed
  and verified successfully. Original messages and diagnostic failures are kept;
  no signed EML was rewritten to obtain a pass.

## Operations and residual gates

Root-owned pilot monitor runs every minute: role health, firewall presence, sustained
low memory, disk/inodes, TLS expiry and snapshot age. It stops only the pilot on
critical faults. A native selective backup/export timer is enabled daily at02:15
Europe/Paris. Completed archives are under
`/srv/infra-mail-pilot-backups/exports/`; no live Maildir copy or automatic purge.
An off-host coherent archive is already pinned on testbox and verified against
its sealed contents, permissions and nanosecond message timestamps. Unattended
remote pull is **not configured**; testbox's SSH client lacks an established
host-key path to this VPS. Do not disable SSH host-key verification. An operator
must pull completed exports until a reviewed unattended path is configured.

Authoritative new evidence: **testbox**
`/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-activation-20261207/`.
Same-path controller evidence on asohka; target execution evidence:
`/home/debian/artifacts/infra-layer/MAIL-07B/pilot-activation-20261207/`.
Old preparation and MAIL-07AR runs remain unchanged and pinned. Do not publish
private credentials, recipient addresses, full operational logs or original EML.

Remaining external actions: pilot MX and matching PTR in owner consoles, verify
actual propagation, then send only approved controlled messages and obtain mailbox
placement/full authentication headers. Official IP reputation lookup remains
unverified because the available web tool cannot retrieve the official page.
Owner Thunderbird acceptance remains separate from the26 successful protocol
checks. Overall completion status remains **MAIL_07B_BLOCKED**, although the pilot
service is installed and protocol-operational. No public security exception is
waived and no Internet-deliverability or Thunderbird pass is inferred.
