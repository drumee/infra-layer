# Real architecture and differential audit

The standalone generic capability is `capabilities/mail-service`, distinct from
the older capture/relay capability. Postfix receives SMTP25 and submits on
465/587/private1587; Dovecot provides IMAPS993, Unix LMTP and SASL. OpenDKIM signs
authenticated outgoing mail. A bounded Node policy process implements socketmaps,
sender/header grants, admission barriers and account sending limits. It is not a
spam classifier or an SPF/DMARC verifier. Dovecot stores Argon2id verifiers and
uses Maildirs keyed by stable UUID. Debian owns the transactional SQLite
administrator, checkpoints, restore and operator CLI. Secrets use existing
protected references and password FDs; no application-specific runtime dependency
is added to Infra Layer.

Postfix/Dovecot use edge/control networks; policy and signer have only control.
Control has no host binding. LMTP/auth sockets are not mounted into applications.
Maildirs, spool, TLS generations, registry and policy counters live beneath the
existing owner-marked durable root. All mailbox storage uses service UID5000;
isolation is Dovecot namespace/auth isolation and container/mount boundaries,
not distinct host Unix UIDs per mailbox. This limits the isolation claim.

| Capability | Available / inherited proof | MAIL-07A differential |
| --- | --- | --- |
| SMTP25, 465, 587, 993, private submission | MAIL-02/03/04/06 | Reuse unchanged daemons and policies; fresh isolated protocol campaign |
| Direct MX / explicit smarthost | Later local MAIL-07 commits 9866ab8, ee593d0, aeeb8a0 | Reuse direct-MX mode; cold route transition remains laboratory-only and its interrupted campaign is unqualified |
| Multiple domains / DKIM | Static service spec and one key/selector per domain | Fresh two-domain/four-box fixture and independent signature verification |
| Domain create/delete | Domains sealed into service transport; no administrative domain namespace | Missing live domain lifecycle; do not edit SQLite/bootstrap files to simulate it |
| Accounts, aliases, quotas, sender grants | MAIL-03 transactional CLI and runtime projections | Reuse; rotate SMTP/IMAP credentials natively; alias targets are UUID mailboxes only |
| External forwarding / loop handling | Not represented by registry schema | Missing; do not call a local alias an external redirection |
| Storage / checkpoint recovery | MAIL-05 exact frozen replacement-ext4 campaign | Retain and reference; fresh queue restart/IMAP tests only, not a new complete recovery qualification |
| TLS generation renewal | Existing rotate/reconcile primitives; provided certificate model | Fresh trust/name negatives; public issuance/automated renewal ownership remains a deployment prerequisite |
| Abuse protection | Dovecot penalties, Postfix connection limits, persistent 60/min account policy | Existing controls retained; no fresh native E04/E05 verdict claimed |
| Incoming filtering | Recipient/policy gates; OpenDKIM `Mode s`, inbound milters empty | SPF/DKIM/DMARC verification and antispam missing; blocks full professional-mail verdict |
| Public network | Private activation rejects enabled public listeners | New pure exposure plan only; no production activation contract bypass |
| Application configuration | Standard SMTP/TLS/AUTH; MAIL-04/07 adapters | No business logic change; fresh generic protocol consumer only |

The main checkout was not a suitable feature base. MAIL-05/06 are stacked draft
PRs rather than a merged production release. The later MAIL-07 branch existed
locally and had not been delivered as a remote PR at audit time. Its sources and
failed route receipts were inspected before choosing the feature base. Older
main-branch integration/hosted failures are not declared resolved by this suite.
