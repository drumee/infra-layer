# Pilot operations

These commands become usable after installation. Use a fresh debian session with
Docker access; protect command logs. Existing guarded CLI operations and coherent
backup semantics are retained from [MAIL-07AR operations](../mail-07ar/operations.md).

```sh
ctl() { node /opt/infra-mail-pilot/debian/profiles/mail/operator.js "$@" --config /srv/infra-mail-pilot/config.json --json; }
ctl mail status
ctl mail mailbox list
docker ps --filter label=com.docker.compose.project=infra-mail-pilot
docker exec infra-mail-pilot-postfix-1 postqueue -c /config -p
docker exec infra-mail-pilot-postfix-1 postqueue -c /config -j
docker logs --since 1h infra-mail-pilot-postfix-1
docker logs --since 1h infra-mail-pilot-rspamd-1
docker logs --since 1h infra-mail-pilot-policy-1
docker exec infra-mail-pilot-rspamd-1 rspamadm configtest
docker stats --no-stream
df -h /srv /var/lib/docker
df -i /srv
free -b
openssl s_client -connect mail-pilot.oxymot.fr:993 -servername mail-pilot.oxymot.fr -verify_hostname mail-pilot.oxymot.fr -verify_return_error </dev/null
systemctl status oxymot-acme-renew.timer
```

Correlate Postfix queue IDs, 4xx/5xx, deferred age and Rspamd symbols; redact
addresses/content before publishing evidence. Do not enable password or message-body
logging. Investigate DNS, quota, remote policy and TLS before retrying. Never delete
or blindly flush queues to obtain a successful verdict. Scanner failure must
remain temporary rejection, with no fail-open workaround.

Account create/alias/password/disable/enable/quota commands, revision guards, password
FD input and domain/DKIM rotation are directly documented in the linked operations
page. Substitute `test@pilot.oxymot.fr`, this ctl wrapper and approved new identities;
use the integer applied_revision for account changes and 64-character prepared
revision for domain/TLS/backup operations. External forwarding remains deferred.
Domain changes have a short maintenance window. Disable/delete preserves messages.

## Backup and recovery

```sh
ctl mail backup-mailbox test@pilot.oxymot.fr --if-revision SHA256 --request-id UUID --execute
```

This invokes native Dovecot dsync under the service lock and produces a sealed
completed snapshot under `/srv/infra-mail-pilot-backups`. Preserve its manifest,
permissions, ownership and digests. Verify completion/integrity before exporting
that snapshot using the existing Restic mechanism. Keep the existing blog backup
job/retention untouched; create only an approved pilot namespace. Never treat a
live Maildir copy or the local same-disk snapshot alone as disaster protection.
Before daily use, configure an owner-approved off-host destination/credentials,
run a snapshot export and verify recovery into a disabled recovery mailbox.

Restore with `ctl mail restore-mailbox RECOVERY_ADDRESS --backup-id BACKUP_UUID
--confirm-mailbox TARGET_UUID --if-revision SHA256 --request-id UUID --execute`.
Create/disable the dedicated recovery account first. Restore replaces that target;
back up the original before restoring in place. Compare folders, counts, attachment
hashes, flags and internal dates, then reactivate explicitly. Never target another
user to simplify validation. A selective snapshot is not the cold purge contract.

## Admission and routine monitoring

The four-port pilot must not be admitted below an8GB-class RAM allocation or 15 GiB initial free disk.
Monitor six role health states, source restrictions, firewall identity, queue
count/oldest age, failed auth, scanner errors, snapshot/export age, disk/inodes,
remaining TLS validity and renewal-hook success. Alert before 30 days to expiry,
on any failed scheduled backup, sustained queue growth or repeated deferrals.
A missing firewall fence, exhausted disk, sustained MemAvailable below 512 MiB or
any OOM event requires stopping only the pilot via its guarded operator stop,
preserving queue/mailboxes and notifying the owner. Never stop the existing web,
Ghost, database or form stack to make room. Record thresholds and timing in the
pilot-owned timer/monitor configuration at activation; no new heavy monitor is needed.

Certificate renewal uses the new-domain-only hook in [installation](installation.md).
Use new immutable TLS paths and the guarded rotate/reconcile API. Recheck externally
that all TLS endpoints serve the renewed public leaf. DKIM rotation publishes the
new selector first, changes it with guarded domain rotate-dkim and retains the old
public key through queue lifetime plus DNS TTL. No new cryptographic implementation.

## Installed pilot hooks

The actual pilot units are `infra-mail-pilot.service`,
`infra-mail-pilot-firewall.service`, `infra-mail-pilot-monitor.timer` (every minute)
and `infra-mail-pilot-backup.timer` (02:15 Europe/Paris). Inspect with `systemctl
status`/`list-timers` and `journalctl -u UNIT`. Source is in [pilot/](pilot/).
The monitor allows at most120s for health startup, without permitting stopped,
paused or OOM-killed containers. No autorestart bypasses a recovery fence.

Daily backup produces a native sealed snapshot and an atomic completed tar export
under `/srv/infra-mail-pilot-backups/exports/`, with a SHA256 receipt. Pull only
completed `.tar.gz` plus matching `.json` through an existing trusted SSH path
into private off-host storage, verify the receipt and sealed archive contents,
and record the copy. Do not copy `.partial` or an active Maildir. Unattended off-host
pull is pending; scheduled local backup alone does not protect against VPS loss.
Do not prune any snapshot/export until retention and required recovery evidence
are reviewed through the canonical protected mechanism.
