# Security, secrets and authorization

Ghost uses numeric loopback, `requireTLS=true`, `ignoreTLS=false`,
`tls.rejectUnauthorized=true`, `tls.servername=mail.oxymot.fr` and TLS >= 1.2.
The name selects normal public-PKI validation and SNI; it is **not resolved as a
public SMTP fallback**. Production never uses the isolated CA, test passwords,
synthetic domain or test recipient. No certificate validation exception is allowed.

The sidecar shares only Ghost's existing network namespace. Its listener binds
127.0.0.1. No port is published. Only the sidecar mounts the host Unix directory;
Ghost gets the SMTP password secret but does not get the Unix mount. The
sidecar runs UID 23100, no capabilities, read-only filesystem, 64 MiB/0.1 CPU,
32 PIDs and rotated 2 MiB x 3 Docker logs. It reuses the already pinned Ghost
image, avoiding a new package/service dependency. Recreating Ghost's namespace
requires independently recreating this sidecar; no SMTP provider operation follows.

Host units run UID 23101 with no capabilities, protected filesystem/home/kernel,
64 MiB, 20% CPU, 16 tasks and 64 descriptors. Unix directory is 0750, owner
23101/group 23100; socket is 0660. `SO_PEERCRED` must report UID 23100:
even host root connecting directly is rejected by the application check. This
does not claim security against an already compromised host administrator.
Root-owned profiles reject symlinks, extra hardlinks, writable ancestors and
unreviewed fields. No proxy accepts arbitrary hostnames or destinations.

Each host connector bounds concurrency to 4, accepted sessions to 20/minute,
idle time to 60 seconds, absolute duration to 300 seconds and total copied data
to 12 MiB/session. Proxy logs contain only fixed event and role values. SMTP
recipient count and sender quotas are enforced separately at the native milter.
Rolling counters survive policy restart; credential generation changes do not
reset the account's quota. A power-loss durability guarantee for every quota
increment is not claimed (the existing state projection uses rename, not a new
fsync journal). Backup/queue integrity is governed by the unchanged mail owner.

## Credentials and keys

Future SMTP secret: unique >=32 characters, local protected file 0600 under
0700 secrets directory; Compose reads it as a Ghost-only secret. Never pass it
in argv, debug SMTP logging, reports or Git. Dovecot's native Argon2id verifier
is generated through stdin. The administrative snapshot API is authorization-
guarded and contains verifiers: it must never be logged/exported publicly.
Existing verifiers, mailbox passwords, DKIM keys and professional host guard are
preserved. Rotate/revoke only the dedicated account via native registry generation
checks; do not broaden receiving-domain or private-submission source ACLs.

Generate a new **RSA 2048** Somanos DKIM key on Oxymot only after approval,
owner/mode compatible with the existing sealed provider. Proposed selector:
`somanos20261230`. No production key was generated in this phase. The selector
is a proposal; the exact public DNS value cannot exist until that key is created.
Keep its private key out of the source archive. Do not copy Oxymot's DKIM key or
sign Somanos using the Oxymot domain.

## DNS proposal, not applied

1. After authoritative reread, update the existing single SPF TXT at `somanos.com`
   to `v=spf1 ip4:15.235.100.230 include:mx.ovh.com -all`, preserving any additional
   legitimate mechanism discovered in the refreshed record. Do not create a
   second SPF record. Check total DNS lookup budget.
2. Publish the exact generated public key as one logical TXT RR at
   `somanos20261230._domainkey.somanos.com`: `v=DKIM1; k=rsa; p=<generated-public-key>`.
   The placeholder is deliberately non-deployable; export the actual public-only
   value with OpenDKIM/OpenSSL in the approved key-generation step.
3. If authoritative inspection confirms no DMARC policy, propose
   `_dmarc.somanos.com TXT "v=DMARC1; p=none; adkim=s; aspf=s"` initially.
   Preserve any existing stronger policy and reporting configuration. Do not
   invent a reporting mailbox. Production reception requires aligned pass headers.
4. Use TTL 300 during the authorized change, then 3600 after stable reception.
   Do not modify MX, PTR, EHLO, certificates, other TXT or somanos.fr.

Delivery reputation is shared through Oxymot's sending IP even though identities
and DKIM keys stay separate. This cannot be eliminated by a VPN. External
reputation/blocklist and real inbox placement remain future reception checks,
not conclusions inferred from the lab or an SMTP 250.

References: [Ghost configuration](https://docs.ghost.org/config),
[Nodemailer SMTP/TLS](https://nodemailer.com/smtp),
[WireGuard quickstart](https://www.wireguard.com/quickstart/).
Code is developed within this AGPL-3.0-only repository. The lab uses an MIT
Nodemailer input but does not distribute it in the candidate. Future Ox-OS reuse
requires its own licensing review and qualification; no code is automatically
transferred there and no third-party redistribution rights are presumed.
