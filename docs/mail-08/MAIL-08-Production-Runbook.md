# MAIL-08 — Production reception runbook

Status: preparation only. This lot authorizes isolated qualification, not installation,
DNS changes, real mail or application activation. Obtain reception of the exact SDK
archive, producer source, qualification evidence and deployment plan first. No npm
publication, global platform update or production database editing is part of delivery.

## Preconditions and scope

1. Refresh the independent MAIL/VPN/Ghost baselines and verify native host identity,
   all installed SDK members, owner/storage seals, approved runtime images, queues,
   timer results, disk/memory and neighboring services. Preserve the old program tree.
2. Inventory every owner CLI, backup, restore, monitoring and timer entry point. Stage
   a complete immutable producer release with its own complete SDK consumer. Never
   point an old checkpoint reader at a new authority or overlay its installed files.
   Repoint only approved MAIL entry points at the received program release, atomically;
   preserve their previous targets, configuration, schedules and receipts for rollback.
   Preserve the existing `create-mailbox` convenience interface as well: its default
   operator pathname must resolve to the received release, or its explicit `--operator`
   must be planned. Never leave that helper invoking an old SDK against schema 2.
3. Verify the entire archive SHA-256/SHA-512 against the received source receipt.
   Run `node profiles/mail/acquire.cjs /absolute/path/to/received-sdk.tgz` in the fresh
   release as the service owner. Acquisition verifies all 58 members. Any mismatch
   refuses installation. Do not repair a mismatch by regenerating a production lock.
4. Capture an independent MAIL-owned pre-operation checkpoint, encrypt it for the
   existing custodian, verify its off-server copy and perform a real isolated restore.
   Preserve the exact old reader/SDK/source receipt and all original identity authority.
   A successful upload or checksum alone does not qualify restoration.
5. Agree a short provider maintenance window for the code-only native upgrade and
   domain/DKIM catalog phase. These operations preserve durable state/queues but
   may recreate the four provider containers. No Ghost operation triggers them.
   Hot account/credential/quota operations preserve provider container lifetimes.

## Controlled sequence

All commands below are owner operations from the received producer tree. `CONFIG`
means the existing protected MAIL configuration, not a newly invented authority.
Record exact revisions/request UUIDs before executing and retain the output.

```sh
bin/drumee-ctl --profile mail mail status --config "$CONFIG" --json
bin/drumee-ctl --profile mail mail upgrade runtime --config "$CONFIG" \
  --if-revision "$RUNTIME_REVISION" --request-id "$UPGRADE_REQUEST" --execute --json
bin/drumee-ctl --profile mail mail schema status --config "$CONFIG" --json
bin/drumee-ctl --profile mail mail schema up --config "$CONFIG" \
  --if-revision "$ADMIN_REVISION" --request-id "$SCHEMA_REQUEST" --execute --json
```

The native code-only upgrade is an existing owner-maintenance operation, not a
platform upgrade. The database migration is explicit, transactional and journaled;
there is no database recreation. Refresh the administrative revision between changes.

Generate a dedicated RSA key locally in protected service-owned storage, or provision
it through the existing secret mechanism. Do not print/copy it into reports or Git.
Choose a production selector/key reference and record the public DNS value separately.

```sh
bin/drumee-ctl --profile mail mail sender-domain create somanos.com \
  --dkim-selector "$DKIM_SELECTOR" --key-ref "$DKIM_KEY_REF" --key-file "$DKIM_KEY_FILE" \
  --config "$CONFIG" --if-revision "$ADMIN_REVISION" --request-id "$DOMAIN_REQUEST" \
  --execute --json
bin/drumee-ctl --profile mail mail account create ghost-somanos --sender-only \
  --envelope-from contact@somanos.com --header-from contact@somanos.com \
  --per-minute 10 --per-day 100 --max-recipients 5 --password-fd "$SECRET_FD" \
  --config "$CONFIG" --if-revision "$ADMIN_REVISION" --request-id "$ACCOUNT_REQUEST" \
  --execute --json
```

A descriptor is opened by the approved secret-input mechanism, never a password
argument/environment value or an example literal. Creation leaves the identity
**disabled**. Enable it only after sender/reply reception, DNS/TLS and scoped private
transport have been accepted. No receiving domain or fictitious mailbox is created.
Existing receiving domains remain mixed domains with their existing mailbox contracts.

For an interrupted operation, retain the exact request and evidence. Read-only
`status`/`doctor` never repairs it. Use explicit `mail reconcile --execute --json
--config "$CONFIG"`, or replay the exact pending request. Never clear barriers or
edit SQLite/native journals manually. Changed intent with the same request ID refuses.

## Application and DNS gates

Before a separate Ghost activation:

- Confirm `contact@somanos.com` actually receives replies. No such reception is
  inferred merely from confirmation of the desired From address.
- Audit the current SPF record and verified relay egress IP; merge the authorization
  into the existing single SPF record. Preserve existing senders and all MX records.
- Publish the public key for the approved selector under somanos.com; verify lookup,
  native domain selection and DKIM alignment. Never publish laboratory keys.
- Preserve an existing DMARC policy; if absent, propose a monitored policy and an
  authorized reporting address. Do not invent a reporting mailbox or weaken policy.
- Reuse the received byte connector and exact WireGuard flow. Ghost is not a VPN
  peer. No Docker subnet/default route/NAT/general forwarding or public SMTP fallback.
- Require SMTP AUTH, STARTTLS, trusted certificate/name validation, exact envelope
  and header grants. Inject the secret only into Ghost, not the byte connectors.
- Keep newsletters, public memberships, paid subscriptions and external analytics off.

No production DNS value is guessed from a historical IP. Produce exact records from
fresh deployment evidence before asking the DNS administrator to apply them. There
are no real Internet sends during this qualification. Future mailbox delivery tests
require authorized recipients and actual headers/inbox evidence; SMTP 250 is insufficient.

## Reception and rollback

Test SMTP/IMAPS, native supervision/catalog coherence, host/storage/member guards,
independent account quotas/rotation/revocation, encrypted backup, verified off-server
copy and real restoration using the new reader. Observe actual existing timers;
manual runs do not qualify their schedules. Retain the old reader for historical data.
No host reboot is implied. Re-qualify the deployed Ghost/MySQL image combination in
its actual target environment; a laboratory database variant is not proof of that image.

Functional rollback is deliberately explicit: revoke/delete the new application
identities, retire only their sender-domain catalog entries, clear remaining live
new quota features through the CLI, then request schema down with a fresh revision
and UUID. Down refuses live features; no rows are reset to an old global snapshot.
Historical audit/tombstone reservations remain preserved. Never remove receiving
mailboxes or mail data to make a downgrade pass.

Exact old-program recovery uses the retained old writer-compatible reader and
pre-operation checkpoint on authorized replacement storage. Preserve the newer
source and all post-checkpoint mail/queue data until reconciliation is decided;
do not silently discard messages to recover old code. The old native SDK's blanket
recovery-marker maintenance refusal is retained, not patched in place. A direct
old-code downgrade after a released checkpoint must not be promised as equivalent
to the tested restoration path. See the migration/qualification report for evidence.
