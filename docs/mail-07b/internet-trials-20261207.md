# Controlled Internet trials — 2026-12-07

Verdict: `MAIL_07B_BLOCKED` because of significant provider deliverability failure.

Exactly two outgoing submissions were made: one Gmail and one Yahoo. No replay,
queue flush or provider workaround was performed. Both used direct destination
MX TCP/25 with an empty external relayhost. Authoritative PTR now resolves to
mail-pilot.oxymot.fr; pilot MX is published and main oxymot.fr MX is unchanged.

| Area | Actual result |
| --- | --- |
| Gmail outbound | Remote SMTP250; owner confirms receipt in spam, SPF/DKIM/DMARC PASS |
| Gmail inbound | Owner replied; one matching message available through IMAPS; trusted local Authentication-Results reports SPF/DKIM/DMARC PASS |
| Yahoo outbound | 553 5.7.2 TSS09 at MAIL FROM: sending IP permanently deferred; provider explicitly says retries will not succeed |
| Outlook | NOT_PROVIDED; no test |
| SMTP Submission / IMAPS / TLS / exposure security | Retained external protocol evidence; no new defect observed |
| Thunderbird | Owner graphical acceptance still pending; IMAPS verification is not a Thunderbird test |
| Operations / rollback | Retained controlled pilot stop/restart and selective restore evidence; unattended off-host backup remains a reservation |

Gmail authentication results are owner attestations for the outgoing message;
inbound results were independently read via verified TLS IMAPS, read-only.
Only provider labels, counts and authentication booleans were exported. No real
message headers, identifiers, bodies or personal recipient addresses were exported.
No attachment receipt claim is made for this reply.

The pilot DMARC record deliberately uses `p=none` for initial monitoring. A
“DMARC Policy Not Enabled” warning about enforcement does not contradict a
DMARC PASS. Quarantine/reject would request action on failing messages; changing
policy is not a demonstrated remedy for spam placement or Yahoo's IP rejection.
See the [DMARC FAQ](https://dmarc.org/wiki/FAQ). No public policy was changed.

Evidence on testbox:
`/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-activation-20261207/evidence/`

- `incoming-provider-aggregate-c4507ff8911e4d0aa40f120a2106fdb1.json`
- `provider-transport-aggregate-153edec1e8934786a34e19686abff0a1.json`
- `provider-dns-admission.json`

The deployed approved archive remains b09322f payload / 61446b0 reference,
SHA25631907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f.
Later source corrections have not been deployed. Existing mailbox/provider and
main MX remain unchanged. See [Yahoo remediation](yahoo-remediation.md).
