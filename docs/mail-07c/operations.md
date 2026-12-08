# Production operations

Use SSH as debian. Keep passwords in private files or inherited descriptors, never
arguments, Git or logs. Historical pilot paths are the production paths; do not
rename mounted stores or change their inode identity to make names look cleaner.

```sh
umask 077
mailctl() { node /opt/infra-mail-pilot/debian/profiles/mail/operator.js mail "$@" --config /srv/infra-mail-pilot/config.json --json; }
mailctl status
mailctl mailbox list
mailctl account list
node /opt/infra-mail-pilot/debian/profiles/mail/operator.js doctor --config /srv/infra-mail-pilot/config.json
systemctl status infra-mail-pilot.service infra-mail-pilot-monitor.timer infra-mail-pilot-backup.timer
```

Administrative revision is the integer applied_revision from `mailctl status`.
Domain/identity/source/TLS/backup operations use the64-character revision in
`/srv/infra-mail-pilot/service/durable/operator-state/prepared.json`. Generate a
fresh UUID for each new intent; preserve it for reconciliation of that intent.

## Accounts and aliases

Owner-requested post-closure convenience command, installed separately from the pinned SDK:

```sh
create-mailbox person@oxymot.fr
create-mailbox person@oxymot.fr --quota-mib 2048
```

Run as debian on the server. Password entry and confirmation are masked by the
existing operator; no password file is needed. Native minimum is 16 UTF-8 bytes.
Default quota is 1 GiB. Successful creation enables receiving, IMAP and SMTP.
No mailbox is created by installing the wrapper. Existing-account conflicts are
refused; interrupted/partial operations require status/reconciliation, not blind retry.
The wrapper is maintained in Debian `profiles/mail/create-mailbox`; see
[its usage](https://github.com/drumee/debian/blob/feature/mail-07-internal-relay/docs/mail-07c/create-mailbox.md).
The lower-level commands below remain available.

Examples require approved real addresses; they do not authorize invented accounts.

```sh
mailctl mailbox create ADDRESS --quota-bytes 1073741824 --password-fd 3 --if-revision N --request-id UUID --execute 3</private/password
mailctl mailbox enable ADDRESS --scope all --if-revision N --request-id UUID --execute
mailctl alias create ALIAS --mailbox ADDRESS --if-revision N --request-id UUID --execute
mailctl alias delete ALIAS --if-revision N --request-id UUID --execute
mailctl mailbox password ADDRESS --password-fd 3 --if-revision N --request-id UUID --execute 3</private/new-password
mailctl mailbox quota ADDRESS --bytes 2147483648 --if-revision N --request-id UUID --execute
mailctl mailbox disable ADDRESS --scope all --if-revision N --request-id UUID --execute
```

Creation alone does not grant SMTP submission. Disable/delete retains messages;
purge is a separate destructive contract and is not part of this deployment.
External forwarding is deferred; local aliases remain supported.

Generate a2048-bit RSA DKIM key with OpenSSL into a new0700 directory, key0600.
Publish its public TXT first. Then use `mailctl domain create DOMAIN --selector
SELECTOR --key-ref secret:domain/key --key-file /private/key.pem --if-revision SHA
--request-id UUID --execute`. The same guarded family supports disable, enable,
logical delete and rotate-dkim. Keep previous public selectors through queue lifetime
plus DNS TTL. These changes have a short cold maintenance and retain data.

## Thunderbird

| Setting | Incoming | Outgoing |
| --- | --- | --- |
| Server | mail.oxymot.fr | mail.oxymot.fr |
| Protocol | IMAP | SMTP |
| Port |993 |465 |
| Security | SSL/TLS | SSL/TLS |
| Username | contact@oxymot.fr | contact@oxymot.fr |
| Authentication | Normal password over TLS | Normal password over TLS |

Alternative SMTP:587, STARTTLS mandatory. Do not accept certificate exceptions.
The owner can display the initial password **only in their own terminal**:

```sh
ssh debian@oxymot.fr 'cat /srv/infra-mail-pilot/secrets/contact-production-password'
```

Do not paste it into chat. Rotate through the mailbox CLI if required; update all
clients through the existing secret mechanism. The owner confirmed resolution of
the HTTPS identity warning and, on 2026-12-08, all five production Thunderbird
checks. This owner attestation is recorded separately from the pilot recipe.

## Queues, rejected messages and security

```sh
docker exec infra-mail-pilot-postfix-1 postqueue -c /config -j
docker exec infra-mail-pilot-postfix-1 postqueue -c /config -p
docker logs --since 1h infra-mail-pilot-postfix-1
docker logs --since 1h infra-mail-pilot-policy-1
docker logs --since 1h infra-mail-pilot-rspamd-1
docker exec infra-mail-pilot-rspamd-1 rspamadm configtest
df -h /srv
df -i /srv
free -b
journalctl -u infra-mail-pilot-monitor.service --since today
```

Redact addresses, identifiers and content before exporting logs. Investigate remote
4xx/5xx, queue age, quota, DNS and TLS. Never blindly flush/delete queues. Yahoo553
TSS09 is a permanent rejection: users receive a DSN, not a silently retried message.
Do not resubmit until provider resolution or explicit owner request.

The native8-attempt/60s authentication gate is unchanged. Do not perform repeated
SMTP AUTH as a2s health probe: it consumes the legitimate account's admission budget.
The form uses the native HTTP readiness probe; central mail monitoring covers the
mail roles. A restriction expires normally; do not erase security state to pass tests.

## Private application transport

```sh
systemctl status infra-mail-private-client.service infra-mail-oxymot-private.socket infra-mail-oxymot-private.service
docker inspect infra-mail-private-client
sudo nft list chain inet oxymot_guard input
```

The holder is stateless, unprivileged and volume-free, using an already-qualified
image. Its dedicated10.77.7.10 source is the native authorization boundary; the
original application source/bridge is checked at the host socket. The proxy has no
mail credentials and never terminates TLS. Preserve gateway rejection.

If the application is redeployed, verify its owner labels, exact IP, bridge ID and
private host gateway before atomically updating the owned private rule. Do not
allow a Docker CIDR. Configuration is `/etc/infra-mail-pilot/private-oxymot.json`.
The controller reapplies only its own nft table and identified input grants.

The form uses the existing secret reference; its distinct native account is
oxymot-contact with contact-only envelope/header sender grants and a contact DSN
mailbox. The retained legacy local relay shares the existing application credential
for rollback; do not rotate one consumer independently while it remains required.
No external SMTP provider is needed on the new nominal message path.

## Backup and recovery

Local native snapshots and configuration capture are encrypted with GPG for the
private recovery key held on testbox. Local production runs do not contact testbox.
Daily local timer:02:15 Europe/Paris. Off-host pull: hourly, persistent systemd timer.

```sh
sudo systemctl start infra-mail-pilot-backup.service
systemctl status infra-mail-pilot-backup.service infra-mail-pilot-backup.timer
journalctl -u infra-mail-pilot-backup.service --since today
cat /srv/infra-mail-pilot-backups/production-exports/latest.json
ssh testbox 'sudo systemctl start infra-mail-production-pull.service'
ssh testbox 'sudo systemctl status infra-mail-production-pull.timer infra-mail-production-pull.service'
```

Testbox storage: `/home/somanos/backups/infra-layer/mail-production/`.
Private recovery key directory: `gnupg/`,0700; never publish/export it to the VPS.
Each received ciphertext has a hash/size receipt. Source timestamps older than26h
fail the pull even if a stale archive can still be fetched. OnFailure logs
BACKUP_FAILED; inspect failed units and compare last-success/last-failure times.
A controlled network-denial probe and recovery have been exercised.

Retention: at least30days and the latest seven verified daily backups. Preserve
required recovery/qualification evidence indefinitely. Automatic deletion is disabled;
review capacity and retention monthly before any approved pruning. The unchanged
canonical Infra Layer artifact cleanup remains preview-only by default and applies
only to manifest-eligible runs under HOME/artifacts. Do not use age-based deletion
or apply that tool to live backup roots outside its contract.

Restore into a dedicated disabled recovery mailbox first. Decrypt the off-host
bundle **to a private output file**, verify its outer receipt and inner manifest,
then validate snapshot paths, owner metadata, digests and permissions. Import only
the admitted immutable snapshot under the service lock, retaining its original copy.
Do not relocate the mounted backup-store root or forge a snapshot manifest.

```sh
mailctl restore-mailbox RECOVERY_ADDRESS --backup-id BACKUP_UUID --confirm-mailbox TARGET_UUID --if-revision SHA --request-id UUID --execute
```

This exactly replaces that disabled target. Back it up first. Compare message
hashes, folders, flags, internal dates and permissions before any explicit enable.
Never restore over another production user to simplify testing. The executed
MAIL-07C off-host recovery and its receipts are in the pinned qualification run.

## TLS renewal and rollback

The existing ACME timer now renews mail.oxymot.fr with mail-pilot as a SAN. The mail
hook validates chain/name/key, rotates to an immutable native generation, and tests
and reloads Nginx. Old generations remain available. Check:

```sh
systemctl status oxymot-acme-renew.timer
openssl s_client -connect mail.oxymot.fr:993 -servername mail.oxymot.fr -verify_hostname mail.oxymot.fr -verify_return_error </dev/null
```

DNS rollback is in dns-owner-actions.md. Preserve queues and mailboxes. Software
rollback uses the retained verified SDK and guarded code-only upgrade on the same
specification; identity/source changes have their explicit journal reconciliation.
Never replace prepared files or edit seals to force startup.

Form rollback reference is retained privately in the target run as
form-rollback-reference.json; the previous immutable configuration and candidate
remain intact. Use its qualified minimal-application operator with the saved config
and explicit rollback revision. Preserve umask022 for declared public native config
artifacts; secrets remain0600 and directories0700. Do not chmod sealed candidates.
No full VPS restore, new live DNS rollback or mailbox migration is claimed.

## Controlled service updates

A PR merge is not a deployment. Do not run git pull, npm install against a floating
version or an unattended image upgrade in the production service. Keep the current
package and Debian archive hashes, configuration, prepared revision and latest
verified off-host backup before maintenance. Review the exact new consumer lock and
applicable differential checks; stage and verify the corresponding archives separately.

Run the existing operator preflight before switching SDKs. During an explicitly
approved maintenance, use the code-only `mailctl upgrade runtime --if-revision SHA
--request-id UUID --execute` contract with the exact staged SDK, retaining the current
SDK and all persistent stores. Reconcile a failed journal operation before retrying;
do not force edit prepared.json or a seal. Restart/verify the existing timers and
role health after maintenance. The production MAIL-07C upgrade receipts illustrate
the executed sequence; they are not an automatic updater. Further identity/source
changes use their own guarded contracts, not an unrestricted upgrade.

## Daily operator checklist

On the VPS: inspect service/monitor/backup failed units, SMTP queues and oldest deferred
messages, storage/quota headroom, certificate expiry and the local export receipt.
On testbox: inspect the hourly pull timer, last-success source/copy timestamps and
last-failure timestamp, and failed units. Journal-only alerts require operator review:
no email/paging escalation is implemented. A stale transfer or failed timer must not
be dismissed merely because a previous ciphertext still exists. Keep the recovery
key available on testbox and review retention/capacity monthly.

The domain/account/password/backup/restore commands above are the existing qualified
interfaces. MAIL-07C-CLOSE itself introduced no new feature. The owner subsequently requested
the standalone create-mailbox convenience wrapper documented above. See closure.md for accepted incidents and merge-readiness.md for the
stacked integration order.
