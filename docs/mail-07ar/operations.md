# Daily operations

Use the Debian mail profile and its pinned Infra Layer package. Examples use
synthetic names; substitute an approved configuration and protected secret files.
No example authorizes production changes. The CLI shares the existing service
lock, SQLite authority, request journal and generation-bound credentials.

```sh
ctl() { drumee-ctl --profile mail "$@" --config /etc/drumee/mail.json --json; }
ctl mail status
ctl mail mailbox list
ctl mail mailbox show user@example.test
```

Account mutations require `--execute --request-id UUID --if-revision N` (the
integer `applied_revision` from status). Passwords use a masked terminal or an
already-open file descriptor, never command arguments or environment variables.
Use a fresh UUID for each new intent; retries use the original UUID and intent.

```sh
ctl mail mailbox create user@example.test --quota-bytes 1073741824 --password-fd 3 \
  --execute --if-revision N --request-id UUID 3</root/private/new-password
ctl mail alias create sales@example.test --mailbox user@example.test \
  --execute --if-revision N --request-id UUID
ctl mail alias delete sales@example.test --execute --if-revision N --request-id UUID
ctl mail mailbox password user@example.test --password-fd 3 \
  --execute --if-revision N --request-id UUID 3</root/private/new-password
ctl mail mailbox disable user@example.test --scope all --execute --if-revision N --request-id UUID
ctl mail mailbox enable user@example.test --scope all --execute --if-revision N --request-id UUID
ctl mail mailbox quota user@example.test --bytes 2147483648 --execute --if-revision N --request-id UUID
ctl mail mailbox delete user@example.test --execute --if-revision N --request-id UUID
```

Mailbox creation does not implicitly grant application privileges. Enable only
needed scopes. SMTP-only application identities use `mail account create ID
--envelope-from ADDRESS --header-from ADDRESS --dsn-mailbox ADDRESS`, password FD,
then a separate `mail account enable ID`, with the same mutation guards. Grants
must belong to hosted active domains and resolve to an available local mailbox.
Never trust Docker CIDRs wholesale: allocate specific private sources and accounts.

Disable/delete retains data. Credential changes revoke the affected IMAP sessions
and invalidate the SMTP principal generation at the next message transaction.
Other users retain sessions. Logical domain deletion retains mailbox identities,
keys and data as tombstones; there is no automatic garbage collection.

## Domains and DKIM

Domain maintenance uses the **64-character prepared runtime revision**, not the
SQLite integer revision. Read it from the protected service root:

```sh
jq -r .revision /srv/mail/durable/operator-state/prepared.json
umask 077
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out /root/private/domain-dkim.pem
ctl mail domain create example.test --selector mail2026b \
  --key-ref secret:mail/example-b --key-file /root/private/domain-dkim.pem \
  --execute --if-revision SHA256 --request-id UUID
ctl mail domain disable example.test --execute --if-revision SHA256 --request-id UUID
ctl mail domain enable example.test --execute --if-revision SHA256 --request-id UUID
ctl mail domain rotate-dkim example.test --selector mail2026c \
  --key-ref secret:mail/example-c --key-file /root/private/domain-dkim-next.pem \
  --execute --if-revision SHA256 --request-id UUID
ctl mail domain delete example.test --execute --if-revision SHA256 --request-id UUID
```

The domain candidate validates keys and immutable configuration before its pointer
commit. A **short cold maintenance** stops owned mail containers, preserves spool,
mailboxes and credentials, selects sealed configuration and restarts the same
images. It does not rebuild images or unrelated infrastructure. Schedule a window;
SMTP peers retry temporary unavailability and IMAP clients reconnect. There is no
claim of uninterrupted hot domain reload.

On an interrupted change, keep its request UUID and use:

```sh
ctl mail domain reconcile example.test --decision rollback --request-id ORIGINAL_UUID --execute
# Or --decision commit once the prepared candidate has been reviewed.
```

An incomplete journal fences ordinary startup and registry mutations. Do not edit
prepared files, delete fences, change paths or bypass image/source locks. Explicit
code-only maintenance uses `mail upgrade runtime --if-revision SHA256 --request-id
UUID --execute`; it requires the exact same service specification and key hashes.

Publish a new DKIM selector before activating it in production; retain the old TXT
record through maximum message lifetime and DNS TTL. The CLI never changes DNS.

## Selective mailbox backup and restore

```sh
ctl mail backup-mailbox user@example.test --if-revision SHA256 --request-id UUID --execute
ctl mail mailbox disable recovery@example.test --scope all --if-revision N --request-id UUID --execute
ctl mail restore-mailbox recovery@example.test --backup-id BACKUP_UUID \
  --confirm-mailbox TARGET_MAILBOX_UUID --if-revision SHA256 --request-id UUID --execute
```

Use a dedicated recovery mailbox first. Native Dovecot dsync creates a consistent
mailbox snapshot, including folders, flags, dates and attachments. A sealed manifest
records content digests and ownership. Backup data lives under the configured
backup root, outside container lifetimes. Preserve that root in ordinary Infra Layer
backups; a local selective snapshot alone is not protection against disk loss.

Restoration is an **exact replacement** of the selected disabled mailbox, never an
implicit merge. It holds the quota writer lock, kicks target sessions, aligns the
sealed source INBOX GUID/UIDVALIDITY, runs reverse dsync, then recalculates quota.
Review existing target data and preserve its backup first. Other mailbox paths are
not targeted. Reactivate explicitly after verification. An interrupted restore
keeps the target closed; retry the same backup/target with `--resume` after checking
that no prior writer remains. Reactivation refuses an incomplete restore journal.

Data purge remains a separate destructive operation: the existing cold purge
contract requires a logical tombstone, UUID confirmation, an independently verified
cold purge backup, empty queue and no referencing runtime. A selective dsync UUID
is **not** a substitute for that purge-backup contract. Do not manually remove a
Maildir or reuse a purged identity. See existing MAIL-03/05 purge/checkpoint docs.

## Certificate renewal

Use protected new files from the existing ACME/TLS mechanism, then:

```sh
ctl mail tls rotate mail.example.test --certificate-file /root/private/fullchain.pem \
  --key-file /root/private/tls-key.pem --ca-file /root/private/issuer-ca.pem \
  --if-revision SHA256 --request-id UUID --execute
```

This validates and reloads native endpoints, journals the operation and atomically
updates the configuration's secret-source references so later account/domain
maintenance uses the renewed material. Retry the same UUID/inputs after a lost
receipt; `mail tls reconcile mail.example.test --request-id ORIGINAL_UUID
--execute` resolves a completed switch or native rollback. Keep the old protected
files until rollback/retention review. Ordinary startup rejects expired TLS;
only the explicit renewal/reconciliation API can operate on an expired old leaf,
after the same host/approval checks. New certificates must be currently valid.

## Queues, filtering and monitoring

```sh
docker exec MAILPROJECT-postfix-1 postqueue -c /config -j
docker exec MAILPROJECT-postfix-1 postqueue -c /config -p
docker logs --since 1h MAILPROJECT-postfix-1
docker logs --since 1h MAILPROJECT-rspamd-1
docker logs --since 1h MAILPROJECT-policy-1
docker exec MAILPROJECT-rspamd-1 rspamadm configtest
```

Correlate Postfix queue IDs, recipient disposition, timestamps and Rspamd symbols;
do not enable password or message-body debug logs. Investigate deferred count/age,
repeated 4xx/5xx, disk space/inodes, TLS expiry, scanner/cache health and resource
limits. Alert on queue growth and oldest deferred age, storage exhaustion, disabled
scanner, authentication bursts and failed backups. Do not blindly flush or delete
queues: diagnose DNS, TLS, quota and recipient status first. Rspamd failure causes
temporary SMTP rejection; there is no fail-open bypass. Incoming SPF failure alone
has zero score; DMARC alignment/policy and configurable thresholds govern decisions.
Forged inbound Authentication-Results are removed before local results are added.

SMTP/IMAP admission uses persistent, expiring login/source restrictions and a
bounded per-login aggregate. Unknown users cannot allocate arbitrary state. Native
connection/worker/resource bounds complement the gate. Tune thresholds through
sealed `security` and `filtering` inputs, not ad hoc container edits.
