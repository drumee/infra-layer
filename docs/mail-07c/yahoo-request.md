# Yahoo Sender Support Request — owner submission only

Official entry point: https://senders.yahooinc.com/contact/#sender-support-request
No ticket has been submitted by the agent. Do not include passwords, private keys,
professional correspondence or unredacted recipient/message identifiers.

## Facts and provenance

- Organization: Oxymot. Administrator contact: contact@oxymot.fr.
- Production domain: oxymot.fr; IPv4:15.235.100.230.
- SMTP FQDN and authoritative PTR: mail.oxymot.fr; forward A matches the IPv4.
- Commissioning date: 2026-12-08. New MX/PTR verified on both authorities.
- Service: small business professional email server.
- Traffic: legitimate business correspondence; observed production tests were two
  controlled messages, one Gmail and one Drumee account hosted by Zoho.
- No bulk volume or complaint-rate statistic is available; none is invented.
- SPF authorizes this IP and retains the transitional OVH source. One SPF record.
- DKIM: dedicated 2048-bit RSA key, selector prod20261208, signing domain oxymot.fr.
- DMARC: p=none with reporting and strict alignment. Native DKIM verification passes.
- Owner attests Gmail and Drumee/Zoho receipt, SPF/DKIM/DMARC PASS, spam placement.
  Neither result is Yahoo authentication evidence or an inbox-delivery claim.
- SMTP user submission requires TLS/authentication, sender grants and abuse limits.
  Controlled open-relay and unknown-recipient tests are rejected. Rspamd performs
  inbound filtering; no Docker-subnet trust or unauthenticated external relay.
- Owner reported Spamhaus “has no issues” during MAIL-07B. The agent could not retrieve
  the official result independently; no current independent clean-listing claim.
- Three historical Yahoo tests used the same IP under the pilot identity. The
  production domain has not been retried against Yahoo. Last observation:
  2026-12-08 approximately 07:58 UTC, 553 5.7.2 TSS09 at MAIL FROM, before DATA.
  Earlier observations:2026-12-07 approximately 21:03 and 21:24 UTC.
- Existing primary MX were preserved during MAIL-07B and replaced only in the
  owner-authorized MAIL-07C cutover after recipient/backup/security admission.
- No exhaustive RFC5321/5322 conformity certification is claimed.

## Copy-ready request

Subject: Review requested — TSS09 sending-IP restriction, 15.235.100.230

Hello Yahoo Sender Support,

We operate Oxymot's small business professional email server at mail.oxymot.fr,
IPv4 15.235.100.230. The production domain is oxymot.fr. The service was commissioned
on 8 December 2026 and is intended for legitimate business correspondence, not bulk
marketing. Forward DNS and the authoritative PTR now match mail.oxymot.fr.

Controlled trials to a Yahoo mailbox from this IP were rejected at MAIL FROM:

553 5.7.2 [TSS09] All messages from 15.235.100.230 will be permanently deferred;
Retrying will NOT succeed.

The latest observed rejection was on 8 December 2026 at approximately 07:58 UTC.
Earlier controlled rejections were also recorded on 7 December 2026 at approximately
21:03 and 21:24 UTC. All three used the pilot identity mail-pilot.oxymot.fr
and pilot.oxymot.fr, before final production-identity activation. We have stopped
retrying and have not attempted to bypass this restriction through another IP,
identity or SMTP relay.

Our production configuration uses authenticated TLS submission, explicit sender
permissions, abuse limits, open-relay prevention and inbound Rspamd filtering.
SPF authorizes 15.235.100.230 while retaining the transitional OVH source.
DKIM uses a dedicated 2048-bit RSA key for oxymot.fr, selector prod20261208.
DMARC is p=none with reporting and strict SPF/DKIM alignment. A real Gmail reply
was received over our public MX and retrieved in IMAPS with trusted local
SPF/DKIM/DMARC PASS. Our administrator inspected the received production test messages in Gmail and
a Zoho-hosted domain and reported SPF/DKIM/DMARC PASS. We independently observed
direct destination-MX acceptance, which alone does not establish receipt. Both received the messages
in spam, so we are not claiming satisfactory inbox placement. The administrator
also reported a favorable Spamhaus check; we understand this does not establish
Yahoo's own reputation assessment.

Please review the sending-IP restriction and reputation for 15.235.100.230 and
advise on any specific remediation you require. We are requesting a review, not
a guarantee of inbox delivery. Administrator contact: contact@oxymot.fr.

Thank you,
Oxymot mail administrator
