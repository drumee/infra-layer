# Updated read-only audit

References: MAIL production closure at `a3bb727`, VPN reception `c18f31c`, the
original KA-BLOG-01I audit in the writer repository, and the current VPN policy.
The candidate branch starts at `a3bb727c72c7c2b4c32e9649805a27b99e655830`.
The writer worktree and pre-existing unrelated Infra Layer changes are preserved.

See [public audit receipt](audit-public.json); complete selected, non-secret
observations are retained in the private artifact run. Initial checks were made
on 30 December 2026 at 18:58 UTC. Both hosts are Debian 13.8.

| Component | Oxymot | Somanos |
|---|---|---|
| Hostname | oxymot-fr | somanos-com |
| Docker | 29.9.2 | 29.10.2 |
| Running containers | 12 | 2 |
| Mail | Postfix 3.10.13, Dovecot, OpenDKIM, policy, Rspamd/Redis | None installed by this task |
| Author Ghost | Separate Oxymot blog, preserved | 6.85.1-bookworm, dedicated MySQL 8.4 |
| Existing SMTP transport in author Ghost | N/A | Disabled 127.0.0.1:9; no SMTP password file |
| VPN | wg-infra .1 | wg-infra .2 |
| Current application flows through VPN | Denied | Denied |

Ghost frontend/backend Docker networks are 172.19.0.0/16 and 172.18.0.0/16;
neither is added to WireGuard. The existing mail edge is 10.77.7.0/24.
UIDs 23100 and 23101 are available on both production hosts at audit time.
No Matomo container/endpoint was identified on these hosts: its availability is
not invented or reported as a successful test. The unrelated existing
`oxymot-v2-pull.service` failed state is retained outside this scope.

## Effective native SMTP configuration

Postfix reads `/config` after its entrypoint copies `/source`; inspection uses
`postconf -c /config`. Existing public ports 25/465/587/993 and the private 1587
source ACL remain untouched. Existing SASL identifies app accounts separately
from receiving mailboxes. The current registry has 11 mailboxes and no Somanos
sender domain/account. Failed-authentication controls are already present
(8 attempts / 60 seconds). Public EHLO/PTR remains `mail.oxymot.fr`.
Trusted certificate SHA-256 DER:
`89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad`;
expiry 8 March 2027. No certificate, PTR or EHLO change is proposed.

## Actual Ghost configuration compatibility

A separate read-only process in the existing Ghost container confirmed its
configuration parser converts port to number and secure/requireTLS/trust flags
to booleans. It resolves `mail__options__auth__pass_FILE` to a password value
without retaining a `_FILE` field. The probe used `/etc/hostname`, a public file,
and printed only presence/types, never file content or an actual secret. No
environment, file, container or service configuration was changed. The actual
installed Nodemailer **10.6.7** was copied read-only for isolated transport tests;
its MIT provenance and input archive hash remain in the private evidence.

## DNS and future activation gates

Observed Somanos MX remains OVH; current SPF is the single record
`v=spf1 include:mx.ovh.com -all`. Preserve it and all other legitimate senders.
DMARC/selector lookups encountered a resolver timeout; timeout is not absence.
Requery authoritative DNS before proposing any final policy replacement.
`contact@somanos.com` is confirmed by the author as From. Reply reception still
needs explicit confirmation. One Gmail inbox is authorized privately for later
tests; no Outlook/Yahoo/Zoho inbox has been authorized. No real email was sent.
