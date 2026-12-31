# MAIL-08G — Proposed DNS changes, not applied

Read-only lookup: 2026-12-31 08:35 UTC. Recheck immediately before any separately
authorized DNS change. Preserve MX and every unrelated TXT record.

| Owner | Type | Current value | Proposed value |
|---|---|---|---|
| `somanos.com.` | MX | `100 mx3.mail.ovh.net.` | unchanged |
| `somanos.com.` | TXT/SPF | `v=spf1 include:mx.ovh.com -all` | `v=spf1 ip4:15.235.100.230 include:mx.ovh.com -all` |
| `apps2027a._domainkey.somanos.com.` | TXT | absent | Pending authorized local production key generation; do not publish a fixture key |
| `_dmarc.somanos.com.` | TXT | absent | Optional initial `v=DMARC1; p=none; adkim=r; aspf=r` |

Replace the existing SPF record rather than adding a second one. Recommended
transition TTL 300 seconds, normal TTL 3600 after verification. Do not invent a
DMARC reporting address. Preserve OVH sending authorization and reception.

The verified public relay A is `15.235.100.230`, PTR and public SMTP name remain
`mail.oxymot.fr`; no AAAA is currently returned for that name. Do not alter PTR,
EHLO or certificates to introduce another sending domain. Actual egress and
authentication alignment must still be checked in the authorized activation lot.

DKIM selector proposal is `apps2027a`, key reference `secret:mail-dkim/somanos`.
The exact `v=DKIM1; k=rsa; p=...` cannot honestly be supplied before authorized
RSA-2048 key generation. Production key generation is deferred to approved G2;
only the public value will be included in the eventual DNS request.

The author selected `contact@somanos.com` as From. Actual receipt of replies is
separately awaiting confirmation; MX existence alone does not establish a mailbox.
No test mail was sent. Gmail address authorization is not proof of delivery.

## Conditions for KA-BLOG-01IR-R

Require completed MAIL production reception, exact disabled application identity,
verified reply reception, approved/published SPF and production DKIM with propagation,
DMARC alignment, and a separately received connector/precise VPN flow policy.
Retain end-to-end STARTTLS certificate validation, dedicated SMTP AUTH and no public
fallback. Current VPN application flows remain forbidden. No Ghost, MySQL 8.4,
newsletter or membership configuration is changed in this lot. Future activation
and any delivery tests need their own authorization; no Internet sends occurred here.
