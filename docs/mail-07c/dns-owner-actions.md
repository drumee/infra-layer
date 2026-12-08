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
