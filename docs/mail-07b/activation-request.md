# Consolidated pilot authorization — received and exercised

The owner replied “oui, j’autorise” on2026-12-06 to the grouped request associated
with dossier commit4dd7f8d. Authorization reference:
`b9a13c64-98aa-47e4-b75c-1c3ddca57604`. No PR merge is included. The owner then
confirmed the server upgrade on2026-12-07; the8GB-class target was admitted and
the pilot installed. The original8GiB literal was a nominal-GB/GiB documentation
error; [actual admission and execution](activation-20261207.md) records measured
RAM, fixed limits and the correction. No further resize/reboot was performed.
Pilot MX/PTR and real provider/Thunderbird acceptance remain pending; authorization
for this exact scope persists and is not requested again.

## Exact candidate and target

Core 61446b0b3e833281752e93309bd138e2d4d7ac16 (payload b09322f), Debian
7f3a980f66b3592b9ecd7e8f1afa7334c8e49a58, package/image identities in
[candidate-manifest.json](candidate-manifest.json), protected final bundle on
**testbox** `/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-preparation-20261205/`.
Target: **debian@oxymot.fr**, host vps-c5f4cd75, IPv415.235.100.230.
Only this pilot is installed; existing web, Ghost, form relay and provider remain.

## Requested owner authorization

- Provide at least 8 GiB RAM before admission (current3.74GiB); confirm the provider
  cost/window and any required resize restart. The owner performs provider-console
  actions; no automatic VPS resize or reboot is authorized by this dossier alone.
  Require 15 GiB initial free disk, ext4 and healthy existing services.
- Install the pinned six-role stack under `/srv/infra-mail-pilot`, backups under
  `/srv/infra-mail-pilot-backups`, CLI under `/opt/infra-mail-pilot/debian`; load
  qualified images, add existing sudo operator debian to Docker group, create the
  real host-bound activation receipt, pilot-only boot/firewall/monitor/backup hooks.
- Permit public **IPv4 TCP/25,465,587,993** only, via additive owned host and Docker
  forwarding rules. Keep1587 private, deny public IMAP143/POP and all internal/admin
  services; no public IPv6 mail. Existing SSH/web rules are preserved.
- Publish only the pilot records in [pilot.zone.proposed](pilot.zone.proposed):
  explicit mail-pilot A, pilot MX/SPF, pilot20261205 DKIM and monitoring DMARC.
  Remove an exact mail-pilot AAAA only if one is found in the baseline zone export;
  preserve wildcard/root IPv6 and wait out cached synthesized answers.
- Request PTR 15.235.100.230 → mail-pilot.oxymot.fr through the provider **after**
  forward A resolves. Owner confirms provider product/region, TCP/25 policy and
  anti-abuse status; no restriction is bypassed. Reputation must be checked.
- Obtain a public certificate for mail-pilot.oxymot.fr using the deployed acme.sh
  HTTP mechanism and new challenge-only vhost, with independent renewal/rotation
  hook and one controlled renewal test. Existing web certificate remains unchanged.
- Create only `test@pilot.oxymot.fr` (256MiB quota), local postmaster/abuse/dmarc
  aliases and a disabled recovery mailbox as needed for selective restore proof.
  Deliver the password privately; never publish it in Git/chat logs.
- Authorize limited Internet connection/security checks and at most12 outgoing and
  12 incoming messages, to/from the **Gmail and Yahoo accounts supplied privately
  by the owner**, stored in `evidence/recipients.private.json`. No Outlook account
  is supplied; none is invented or tested. GTUBE stays on the controlled pilot.
- Owner performs actual Thunderbird acceptance and confirms Gmail/Yahoo receipt,
  folder classification and headers. Configure an owner-approved off-host backup
  destination before daily use; preserve existing backup jobs and retention.
- Authorize pilot-only rollback/exercise as documented in [rollback.md](rollback.md),
  including withdrawal of owned pilot records/rules and restoration of the previous
  PTR if needed, **without deleting messages, queues, keys or backups**.

## Residual risks and execution gates

The original4GB target was insufficient; the upgraded8GB-class target is installed. Public TCP/25
policy/reputation, PTR, public TLS renewal, receipt/classification, off-host backup
and Thunderbird are unverified. Provider console/PTR/DNS credentials or owner actions
may be required; no account secret was inspected during audit. Do not start mail
if capacity, firewall, TLS, DNS safety or provider policy fails. Do not call a
successful SMTP250 deliverability. Domain edits still require short maintenance;
external forwarding is deferred; application cutovers remain separate.

Root oxymot.fr MX/SPF, existing accounts and provider, application configuration,
mailbox migrations and PR merges are **outside this authorization**. The requested
pilot approval does not authorize them. Execute approved changes in the dependency
order in installation.md and record each real result in internet-qualification.md.
