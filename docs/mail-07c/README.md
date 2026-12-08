# MAIL-07C — Professional production mail

**MAIL_07C_PRODUCTION_ACTIVE_WITH_RESERVATIONS**

[Closure report](closure.md) · [Operational incidents](incidents.md) ·
[Merge preparation](merge-readiness.md) · [Thunderbird recipe](thunderbird.md)

Owner authorization: deploy production despite Yahoo TSS09, Gmail spam placement,
untested Outlook, deferred external forwarding and short domain maintenance.
This authorization does not waive security, data integrity or service continuity.
No merge or Yahoo support submission was authorized or performed.

## Production identity and inventory

- SMTP/IMAP: `mail.oxymot.fr`, IPv4 `15.235.100.230`.
- Professional mailbox: `contact@oxymot.fr`, quota1GiB, SMTP/IMAP/receiving enabled.
- Local operational aliases: postmaster, abuse and dmarc at oxymot.fr to contact.
- Owner inventory: no historical mailbox; contact was an OVH forwarding address.
  No IMAP message migration applies. Preserve the old forwarding during cache
  convergence; do not delete provider data or invent other professional accounts.
- Pilot domain/accounts retained for continuity. Review retirement after the
  owner confirms the production account; disabling never deletes messages.
- No mail AAAA or SMTP/IMAP IPv6 activation. No POP or administrative publication.

## Software candidate

The installed package is an unpublished prerelease, not an arbitrary stable release:
`0.1.0-alpha.7-mail07c.5`.

- Payload source: `f2d6f5dc2536f8a9c5079a64f4322d948443adf3`.
- Debian companion: `b59220b9bac5e2f0ea6e465c05b64c7446087f59`.
- Archive SHA256: `a1252edb95a984c97c2f6e40937aadd1e27eb964e58b30f639b686ba39f140fe`.
- Native images retained; no image rebuild or production npm dependency added.
- MAIL-07B receipt/query corrections retained. New cold, journaled maintenance
  permits hostname-only or exact-private-source-only changes, with other settings,
  storage identities and credentials protected. Source allocations are bounded
  private /32 entries. The gateway source rejection remains enforced.

See [candidate manifest](candidate-manifest.json),
[operations](operations.md), [qualification](qualification.md),
[DNS/rollback actions](dns-owner-actions.md) and [Yahoo request](yahoo-request.md).

## Actual architecture

The existing Postfix, Dovecot, OpenDKIM, Rspamd and Redis service was evolved in
place. Historical deployment/project names `infra-mail-pilot` and `/srv/infra-mail-pilot`
are deliberately retained to preserve sealed storage and recovery identities.
They do not indicate a laboratory activation: the host-bound environment is production.

Public SMTP25, authenticated465/587 and IMAPS993 use the production certificate.
The pilot name is also covered. A separate HTTPS SNI vhost for the two mail names
returns404 and serves the same certificate; no webmail was introduced. The site
oxymot.fr retains its separate certificate and vhost. ACME renewal rotates the native
mail generation and reloads Nginx after validation. The obsolete pilot-only renewal
entry was retired while its certificate files were preserved.

The Oxymot private client uses a host socket bound only to172.21.0.1:1587, guarded
by the exact application source and bridge. Standard systemd-socket-proxyd joins a
dedicated network namespace allocated by an unprivileged, stateless container using
the already-qualified Node helper image. It connects from10.77.7.10 to the native
private endpoint10.77.7.254:1587. TLS passes through unchanged; the proxy cannot read
the credentials. No volumes, mail data or credentials are mounted in the holder.
The native gateway rejection is preserved; no Docker subnet is trusted.

SMTP credentials, sender grants and DSN mailbox are explicit. Oxymotion and Ghost
are not switched; their independent client parameters are documented. The previous
form relay and its data/configuration remain available for controlled rollback.

## Delivery reservations

Production-domain tests: Gmail and Drumee (hosted by Zoho, per owner) received their
controlled messages in spam. SPF/DKIM/DMARC PASS for both are owner attestations.
Direct destination-MX TCP25 acceptance was observed independently. These results
supersede neither the historical pilot evidence nor its different Drumee placement.

Yahoo TSS09 remains an external incident accepted as nonblocking by the owner.
There was no additional Yahoo trial under MAIL-07C. Outlook is not tested.
No exhaustive RFC5321/5322 conformity or guaranteed inbox placement is claimed.

## Evidence and retained boundaries

Authoritative qualification host: testbox.
`/home/somanos/artifacts/infra-layer/MAIL-07C/production-20261208/`

Target private execution evidence:
`/home/debian/artifacts/infra-layer/MAIL-07C/production-20261208/`

Sensitive original material stays protected on its execution host; exported reports
contain aggregate outcomes. New encrypted off-host backups are independently held on
testbox. MAIL-07A/AR/B evidence is not overwritten. Final execution receipts and
checksums are recorded incrementally; see qualification for actual completion gates.

## Production outcome

The service and sole root MX are active. The real Oxymot contact route returns HTTP200, submits over authenticated private TLS and delivers exactly one message to contact IMAPS. Duplicate suppression and invalid-input rejection pass. The final encrypted export includes all three mailbox snapshots and is verified on testbox. The owner confirms the certificate warning is resolved. An external Gmail reply is present in production IMAPS with trusted local SPF/DKIM/DMARC PASS. The owner confirms all five production Thunderbird checks passed on 2026-12-08; the successful pilot recipe is retained separately.
