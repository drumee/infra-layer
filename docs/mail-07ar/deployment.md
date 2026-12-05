# Deployment and controlled rollback

MAIL-07B must approve public addresses, DNS, issuer, monitoring, restore capacity
and the exact target receipt. This document and firewall example are staged only.
No production deployment, DNS change or provider removal was performed.

## Target contract and prerequisites

Docker and the Debian mail profile use the same immutable Postfix, Dovecot,
OpenDKIM and Node policy payloads. Add the pinned Rspamd image and Redis image,
`filtering`, `security`, and `mailbox_backup: "doveadm-dsync"`. Filtering uses the
control network Milter endpoint; scanner/cache/controller have no host binding.
Rspamd does not sign outgoing mail; submission retains the existing signer.

A professional activation receipt binds normalized transport digest, hostname,
machine ID, Docker version and writable ext4 root device/inode. The protected
Debian `professional_activation` reference includes its SHA256 and a read-only
owner file. It is separate from unchanged MAIL-06 private activation. See
`professional.js`, `professional-activation.cjs` and the controlled fixture for
the exact receipt shape; do not copy a testbox receipt onto another host.

The `controlled` environment retains an internal Docker edge network. Docker29
suppresses actual host publications on such a network even when compose declares
ports. Use it for isolated protocol tests, not as evidence of working public
bindings. The production network profile uses a non-internal edge and an internal
control network. Its qualification must bind loopback on testbox behind a dedicated
DOCKER-USER egress fence. Production mode in that fixture describes configuration,
not deployment to a production machine or permission to expose the host.

Configure enabled public listeners with the approved IPv4 address:25/465/587/993.
Use `planMailExposure` to review the mapping and collisions. The runtime binds
standard ports; alternative host-port overrides in the review projection require
matching supported deployment configuration before activation. Private1587 binds
only the private bridge address and admits exact allocated /32 sources plus valid
credentials and authorized envelope/header identities. Keep143/110/995 closed.
There is no qualified IPv6 SMTP/IMAP transport in this release: deny these ports on
IPv6 and do not publish AAAA. A future IPv6 mail profile needs separate qualification.

`firewall.nft.example` specifies host input plus Docker forwarding/original-
destination checks. Substitute actual interfaces/bridge/public address, inspect
existing rules and validate syntax before installation. It intentionally does not
flush existing firewall/Docker rules. No administration, Redis, database, Milter or
policy endpoint may be exposed. A four-port host-input rule alone does not protect
Docker's forwarding path. Preserve private-source enforcement inside Postfix too.

Use the existing guarded systemd boot unit, which declares durable and backup
mount dependencies and preflight checks. Containers deliberately have restart=no:
blind Docker autorestart could bypass pending recovery fences. Install the unit
through the Debian profile after target review. Monitor service and container
health; do not substitute a generic autorestart policy.

## DNS and TLS preparation (not applied)

Example records below use documentation-only names/addresses:

```dns
mail.example.test.  IN A 192.0.2.25
example.test.       IN MX 10 mail.example.test.
example.test.       IN TXT "v=spf1 ip4:192.0.2.25 -all"
mail2026b._domainkey.example.test. IN TXT "v=DKIM1; k=rsa; p=PUBLIC_KEY"
_dmarc.example.test. IN TXT "v=DMARC1; p=none; rua=mailto:dmarc@example.test"
```

During coexistence, SPF must also authorize the actual existing provider; do not
replace its authorizations blindly. Establish and monitor DMARC reports before
moving to quarantine/reject. Configure a real report mailbox or remove `rua`.
Request the address owner/provider's PTR mapping192.0.2.25 to the same mail hostname
and verify forward-confirmed reverse DNS. No public AAAA is prepared for this
IPv4-only profile. Use one distinct DKIM key/selector per domain.

Provision trusted TLS certificate/key/chain through existing secret projections.
Renew with the existing ACME/TLS mechanism, protect private files, validate the
new hostname/chain/key/expiry, then invoke the guarded `mail tls rotate` CLI (see operations.md), which uses
the existing rotation API and persists the new secret-source references. Use
`mail tls reconcile` after an interrupted rotation; never edit the durable symlink.
Schedule renewal well before expiry and alert separately on renewal errors and
remaining validity. Recheck465/587/993 with ordinary TLS verification afterward.
The lab's synthetic CA does not establish public trust or ACME renewal success.

Before Internet enablement, inspect provider TCP25 restrictions and verify inbound
and outbound TCP25 with controlled external witnesses under MAIL-07B authorization.
The present qualification used internal controlled recipients only. Do not equate
these tests with deliverability, reputation, PTR activation or public reachability.

## Three independent cutovers

1. **Applications:** inventory actual SMTP paths and secrets; switch one application
   at a time to private1587 with TLS, its allocated source and distinct account.
   Verify the real transaction and received message. Keep the previous SMTP config
   and provider credentials available for a reversible application-only rollback.
2. **Internet outbound:** review queue responsibility, SPF/DKIM/PTR/TLS and address
   reputation; enable approved direct-MX egress separately. Keep the existing
   provider contract. A provider/direct route change is a transport change, not a
   registry edit or the domain-only CLI. Use the existing separately authorized
   outbound-transition contract; do not bypass its private/lab restrictions.
3. **Internet reception:** verify target health, recipient map, antispam, quotas,
   backups and monitoring before any MX change. Establish coexistence and explicit
   delivery ownership. Lower TTL ahead of approval, then change MX only in MAIL-07B.
   Expect cached MX overlap and retain the old receiving service during drain.

Do not migrate or destroy an existing mailbox during this lot. Inventory quotas,
folder mappings, flags, dates and UIDs; take a recoverable provider export and
consistent source backup, trial import into a recovery account, compare counts and
hashes, then agree a write freeze/final synchronization window. Keep source data
until the agreed retention and verification period ends. Never treat a raw hot
Maildir copy as a coherent backup.

## Rollback

For domain/config maintenance preserve the original config, request journal and
sealed candidates. Refuse admission while a pointer commit is incomplete; choose
`mail domain reconcile ... --decision rollback --request-id ORIGINAL_UUID
--execute`. This was exercised in the controlled environment after invalid native
key validation, retaining the same spool/mailbox identities and restoring SMTP and
IMAP access. It is laboratory rollback evidence, not a production rollback claim.

For application cutover restore the reviewed original SMTP configuration, retain
accepted queue items and verify one controlled transaction. For public reception
restore the previously approved MX only under separate DNS authorization, keep both
receivers during cached-MX overlap and reconcile accepted messages without blind
replay. For outbound failures preserve queue IDs and final-250 responsibility;
never purge deferred messages or send the same message twice to force a green test.
A package rollback must match the candidate's policy/config/source lock and pending
journals; do not load an older binary onto a newer SQLite schema or credential
projection without its documented migration/recovery path.
