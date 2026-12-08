# Owner DNS actions — MAIL-07C

No OVH DNS API credentials are available in the execution environment. Existing
SSH access does not confer access to the DNS control plane. Apply the following
preparation records in OVH, zone oxymot.fr; leave MX and existing forwarding alone.
Do not remove global wildcard AAAA or existing web records.

| Type | OVH subdomain | Value / action |
| --- | --- | --- |
| A | mail | 15.235.100.230, explicit owner, TTL300 |
| AAAA | mail | No mail AAAA; remove only if an explicit mail AAAA exists. The explicit A owner suppresses wildcard AAAA synthesis |
| TXT | empty (root) | Replace the sole SPF with `v=spf1 ip4:15.235.100.230 include:mx.ovh.com -all`; preserve other TXT records |
| TXT | prod20261208._domainkey | Public key below |

DKIM TXT value (one value; OVH can split quoted DNS chunks internally):

```text
v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnMkeAyqx4sLAWFvtdEIEzbBx5j9Uli8cXBStcg6D5Z1qdd5V9B94U5o6I/ovnPKh/zHCbdNMzVhVfFT/NhQvA/8FUHTpaF+3l4+ImgmGZqjEnAXPQRRChUNYgtuUJhCaWyCXf4dUJcaQgOBwB5T8v2DYXuJmVK/8qZzzv0nXXKiSAdysV0r7Tkr4QOmfjIDv4E+z3vXaF0np5J1KsfrfVdf7loDZrV+dnpuHAr/jwLqWSfD2IKk73H9wk4/Uk2zkZJagIi2L3HH1QHRJr7cT0T5t1wewB083FBa7J5zftOyQY3RJmbBXDsl+o41gdgKkskPNReQDL+03YoGkGqsbpQIDAQAB
```

The 2048-bit RSA private key was generated on the VPS and remains protected there.
No authoritative DMARC TXT was observed in the initial check; confirm this again
before publishing an initial record. Do not weaken an existing policy.

Wait for the operator's readiness signal before changing PTR to mail.oxymot.fr.
Do not change MX yet: contact@oxymot.fr must first be provisioned and receiving,
rollback and backup must be operational. Owner reports no historical mailbox,
only a contact forwarding address; historical provider data is not deleted.

## Production cutover — gates satisfied, owner console action required

The sole validated professional recipient is contact@oxymot.fr. The owner states
there are no historical mailboxes, only this forwarding address. No IMAP message
migration is applicable. Preserve the forwarding configuration and all historical
provider services during DNS cache convergence.

The account, operational aliases, TLS465/587/993 and STARTTLS25, incoming RCPT,
unknown-recipient refusal, open-relay refusal, native DKIM verification, coherent
off-host backup and recovery-mailbox restoration have passed. Identity is now
mail.oxymot.fr; the previous pilot name remains covered by the same public cert.

Apply in the owner control plane:

| Setting | Production value |
| --- | --- |
| Root MX | One MX: priority10, target mail.oxymot.fr. Replace the three OVH MX records; do not retain them as unqualified backup MX |
| PTR for15.235.100.230 | mail.oxymot.fr |
| _dmarc TXT | Replace the single current value with `v=DMARC1; p=none; rua=mailto:dmarc@oxymot.fr; adkim=s; aspf=s` |

No duplicate SPF or DMARC record. Do not remove the root SPF include:mx.ovh.com
while previous authorized sources remain in use. No AAAA mail and no wildcard
changes. Retain mail-pilot A and pilot MX/DKIM/SPF/DMARC for continuity.

### Immediate DNS rollback

Restore the original root MX set if receiving fails:

```text
oxymot.fr. MX 1 mx1.mail.ovh.net.
oxymot.fr. MX 5 mx2.mail.ovh.net.
oxymot.fr. MX 100 mx3.mail.ovh.net.
```

Keep both forwarding and the new mailbox available while caches converge.
Do not delete received messages or flush queues. Root SPF can safely retain the
new IP during rollback. Restore PTR to mail-pilot.oxymot.fr only when intentionally
reverting the nominal SMTP identity; align both sides through guarded identity
maintenance. Keep public TLS SAN coverage for both names. No provider data deleted.
