# MAIL-08 — Administrative contract

Status: implementation/isolated qualification in progress; no production grant.
Controlling sources are the MAIL producer's existing SQLite authority and native
SDK, not the blocked KA-BLOG-01IR standalone administrative prototype.

## Entities

| Entity | Contract |
|---|---|
| Receiving domain | Existing native `domains` and local-delivery policy; mailbox/alias routing only through explicit local identities |
| Sender-only domain | New administrative catalog; DKIM binding and outgoing eligibility; never added to receiving domains or a mailbox table |
| Mixed domain | Existing receiving domain with explicitly granted SMTP senders; do not duplicate it in the sender-only catalog |
| Mailbox | Stable UUID, receiving/IMAP/submission flags and storage quota; an application credential does not allocate one |
| SMTP application identity | Independent SASL account ID and credential generation; no implicit IMAP/receiving right |
| Sender authorization | Exact envelope and header From addresses, separately granted; no wildcard/domain-wide grant |
| DKIM binding | Domain + selector + private secret reference; key material remains in existing protected secret sources, never SQLite/public output |
| Sending quota | Per account, accepted MAIL-stage attempts per minute/rolling day and recipients per transaction; independent of mailbox storage quota |

The legacy mixed-domain account/DSN checks remain unchanged. A new sender-only
identity uses `--sender-only`, has no synthetic DSN mailbox, and must explicitly
declare all three sending limits. It can only use active sender-only catalog
domains. Account role is immutable; update grants, rotate or revoke the identity
without changing another account. Receiving domains remain under existing native
provider-owner maintenance. A receiving/sender-only role collision is refused.

## Authority and projection

The same protected `registry.sqlite3`, owner/inode marker, single-writer service
lock, operation journal, request IDs, private verifier generations, desired/applied
revisions and reconciliation entrypoint remain authoritative. Catalog data is
stored in a `sender_domains(domain,data)` table and desired/applied state; quota
fields stay in account data. No second database or autonomous overlay is added.
Private key file locations are resolved through the existing protected config's
secret-reference map; durable catalog records carry a key reference, not key bytes
or a location that would break after restoration.

The native registry remains `drumee.mail-registry/1` with additive optional sender
domain/limit fields. Existing records project identically. The additive SDK
discovery contract is `drumee.mail-administration/2`; it advertises schema versions
0 (historical unversioned authority) and 2. Source receipt verification precedes
every SDK acquisition. No feature silently migrates an existing authority.

## CLI

All mutations require `--execute --if-revision N --request-id UUID`, with the
existing owner/host/storage guards. Password input remains masked TTY or an
approved inherited FD, never argv. Administrative stdout is structured/redacted.

```text
mail schema status|up|down --config FILE [mutation options]
mail sender-domain list|show DOMAIN --config FILE
mail sender-domain create DOMAIN --dkim-selector SELECTOR
  --key-ref secret:mail-dkim/NAME --key-file PROTECTED_FILE [mutation options]
mail sender-domain enable|disable|delete DOMAIN [mutation options]
mail account create ID --sender-only --envelope-from EXACT --header-from EXACT
  --per-minute N --per-day N --max-recipients N --password-fd FD [mutation options]
mail account update ID [exact grant options]
  --per-minute N --per-day N --max-recipients N [mutation options]
mail account update ID --clear-limits [mutation options]
mail account enable|disable|delete|password ID [existing mutation/password options]
mail reconcile --execute --config FILE
```

`list` has no positional domain. Quotas must be complete, integers and positive:
minute <=60, day <=1000, recipients <=20. Legacy accounts retain their existing
default minute limit when no explicit policy is present. Rate accounting is keyed
to the stable account ID, so credential generation/rotation does not reset quota.
Minute/day limits count admitted SMTP MAIL attempts, including a transaction later
refused at a subsequent stage; they are not inbox-delivery counters. The recipient
limit bounds accepted RCPTs. SMTP can partially accept recipients, so clients must
inspect per-recipient refusals instead of treating a successful `sendmail` return
as acceptance of the entire recipient list.

Create leaves a new account disabled until explicitly enabled. Disabling a domain
invalidates referring account generations and blocks submissions. Domain deletion
requires every non-deleted referencing identity retired first. Domain/key-reference
tombstones survive schema down/up cycles and cannot be casually reused.

## Versioned migration and recovery

The explicit 0 -> 2 migration is one SQLite `BEGIN IMMEDIATE` transaction with
WAL/FULL durability. Schema, state adaptation, preimage and immutable migration
result are committed together, preserving the database inode, owner, existing
records and operation history. Migration request IDs share a collision fence with
ordinary operation IDs. A repeated identical request returns its recorded result;
changed intent or an obsolete expected revision is refused.

Schema rollback requires no pending operation, coherent desired/applied state,
no active sender-only domain, no live sender-only identity/explicit quota and a
legacy-compatible native configuration. It never silently discards an active
policy or rewinds newer mail/account data. Audit/preimage records are retained.
Unknown schema versions and divergent relational/state projections fail closed.

Domain enrollment/removal is an explicit **provider-owner** cold operation because
native sealed DKIM/transport generation requires it. It is a journaled phase of
the SQLite request, followed by the existing barrier/prepare/commit/apply/release
protocol. Explicit reconciliation can recover a native/config commit gap using
that exact pending request. Read-only status/doctor never repairs or restarts.
Ghost/application lifecycle never triggers this operation, backup or restoration.

## Delivery and consumption

Applications receive only SMTP consumption settings/credentials and exact From
grants. They receive no administrative API, database or key access. A complete
unpublished SDK archive, committed source and derived 58-member receipt identify
the program delivery; the old release is retained. Program releases may be staged
immutably, but there remains one live configuration/data authority and one shared
writer lock. An old binary is not promised to understand active schema-2 features:
rollback first retires those features through administration.

Source, packed artifact, qualification, publication and installation are distinct
states. This lot authorizes isolated installation only: no npm publication,
production installation, automatic Ox-OS transfer or PR #50/#52 merge.
