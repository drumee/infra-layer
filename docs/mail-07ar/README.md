# MAIL-07A-R — professional mail candidate

**MAIL_07AR_PROFESSIONAL_MAIL_QUALIFIED_WITH_RESERVATIONS**

The generic IPv4 mail service is qualified in a controlled Docker environment on
testbox. Receiving SPF/DKIM/DMARC and Rspamd, public-service authentication
protections, dynamic administration, selective backup/restore and controlled
configuration rollback are implemented and exercised. The reservations concern
unavailable complete application workflows, short cold domain maintenance and the
explicit MAIL-07B boundary. They do not waive a public-exposure security defect.

This continues [Infra Layer #45](https://github.com/drumee/infra-layer/pull/45),
branch `feat/mail-07a-professional-service`, baseline `05171d1`. The historical
[MAIL-07A report](../mail-07a/README.md) remains a record of its blocked state;
this report supersedes its gaps only where the new matrix provides evidence.
The necessary Debian CLI/profile companion uses its existing
`feature/mail-07-internal-relay` branch. Neither PR is merged by this lot.

| Area | Verdict / boundary |
| --- | --- |
| Internal SMTP relay | Qualified: private1587, exact source allocation, TLS/AUTH, explicit sender grants; generic client and real Ghost |
| Interserver SMTP | Qualified: controlled reception and MX transport, STARTTLS, recipient checks, no open relay, effective receiving authentication/filtering |
| SMTP Submission | Qualified:465/587, mandatory TLS/AUTH, sender grants, rate controls and native single DKIM signature |
| IMAPS | Qualified:993, isolation, credential/session revocation, retained folder/session semantics and fresh persistence/restore |
| Multiple domains | Qualified with operational reservation: dynamic CLI lifecycle and DKIM rotation use a short recoverable cold maintenance, not image reconstruction |
| Accounts | Qualified: real CLI create/quota/alias/rotation/disable/reactivate/delete; distinct explicit cold purge with independent backup |
| Persistence and backup | Qualified: native dsync, recovery/original targets, flags/dates/attachments, unrelated-mailbox protection,6000-message inventory and retained queue identity |
| Security | Qualified within controlled exposure: receiving policies, scanner/cache, authentication expiry/isolation, grants, network bounds, TLS renewal and secret checks |
| Application integration | Qualified with reservations: real Ghost reset transaction and generic client; complete Oxymot/Oxymotion workflows remain unavailable |
| Production preparation | Qualified in laboratory: real loopback bindings of production network profile, staged IPv4/IPv6 rules, native syntax check, renewal, cutover/rollback runbook; actual Internet operation is MAIL-07B |

## Actual architecture

```mermaid
flowchart LR
  MX[Remote MTA] -->|25 STARTTLS| P[Postfix reception]
  P -->|receiving Milter| R[Rspamd SPF DKIM DMARC spam]
  R --> C[Private Redis cache]
  U[Standard mail clients] -->|465 or 587 TLS and AUTH| S[Postfix submission]
  A[Authorized applications] -->|private1587 TLS and AUTH| S
  S --> G[Existing sender policy and OpenDKIM]
  G --> Q[Durable Postfix queue]
  P --> Q
  Q -->|LMTP and quota| D[Dovecot]
  Q --> W[Controlled MX during qualification]
  U -->|993 TLS| D
  D --> B[Durable Maildir by mailbox UUID]
  D --> H[Bounded authentication policy]
  CLI[Existing Debian CLI and SQLite authority] --> H
  CLI --> B
  CLI --> K[Sealed candidates and recovery journals]
```

Core MTA/IMAP/signer images are unchanged. Rspamd is a separate immutable image;
its base-layer identity was checked against the qualified native image. Redis
reuses an existing immutable image. The signed upstream package is
`4.3.1-1~73b8fe1~trixie`; its daemon reports4.3.1-dev. Both identifiers are retained
rather than inferring a different release from the package label. The source
recipe is [Dockerfile.rspamd](Dockerfile.rspamd); exact build/key/image provenance
is retained privately on testbox. No custom spam or cryptographic engine exists.

Rspamd only handles SMTP25 reception. Submission retains the existing policy and
OpenDKIM pipeline. Scanner signing/ARC/controller are disabled. The Milter binds
the control-network alias, not the public edge address. Docker's embedded resolver
resolves internal Redis and forwards external queries to the sealed DNS inputs;
this corrected an observed cache-resolution failure. A generated protected-domain
map ensures spoof checks apply to MIME From even when that domain publishes DMARC
none. Incoming forged Authentication-Results are removed before local results.

## Differential implementation

| Previous gap | Corrective result |
| --- | --- |
| E08/E10: no inbound verifier/antispam | Rspamd/Redis receive-only integration, SPF/DKIM/DMARC alignment/policies, DNS temporary refusal, GTUBE and hosted-domain spoof protection |
| E04: unproven brute-force behavior | Persistent bounded login/source and per-login admission, connection/worker/resource bounds; attacked-user restriction expires without blocking another account at the same IP |
| C01: prepared domains only | CLI create/disable/enable/delete/key rotation; sealed validation, same storage/queue, journalled rollback |
| C02/C09: administrative scope historical | Real SQLite CLI operations, live session revocation and unaffected users, logical deletion and distinct verified purge |
| D05/D06: no selective native proof | Native dsync; disabled-target restore barrier, INBOX GUID/UIDVALIDITY alignment, hashes/permissions/message dates, original/recovery restore and6000-message backup |
| D07: interrupted route campaign | Fresh controlled configuration rollback after invalid native key; old interrupted transport campaign is not promoted |
| Lab-only public activation | Separate explicit host/transport/storage-bound professional receipt; actual production network profile tested on loopback behind an egress fence |
| Application evidence historical | Fresh real Ghost reset mail and generic private client; unavailable full application flows remain isolated reservations |

The authentication campaign first exposed collateral blocking from Dovecot's native
IP-wide penalty. The strengthened profile disables that penalty socket and retains
native failure delay plus the bounded admission policy. Dovecot configuration
syntax, Rspamd reporting syntax, controlled DNS/Redis resolution, restore identity
alignment and large inventory transfer were corrected with retained failed receipts.
Fixture-only assertion/mount/mode failures are preserved and are not counted as
successful aggregate runs. See [evidence](evidence.md).

## Delivery and use

- [Consolidated A–F qualification](qualification.md)
- [Daily administration, backup and TLS renewal](operations.md)
- [Standard SMTP/IMAP client settings](clients.md)
- [Deployment, coexistence and rollback](deployment.md)
- [Review-only firewall rules](firewall.nft.example)
- [Deferred external forwarding](forwarding.md)
- [Evidence references and retention](evidence.md)

External forwarding is **DEFERRED_BY_SCOPE**. No GUI client, public CA/ACME
transaction, public IPv6 mail transport, Internet deliverability or production
rollback is claimed. Native protocol qualification does not imply a GUI client was
exercised. There was no production/public DNS change, Internet qualification mail,
real production account, mailbox migration, provider removal or merge.
