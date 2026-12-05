# Internet qualification worksheet

All rows below are **NOT_EXECUTED_AUTH_REQUIRED** at preparation time, except the
explicit missing-provider row. Public DNS reads, SSH inventory, dry Compose parsing
and `nft -c` are preparation evidence, not Internet SMTP/IMAP passes. Preserve raw
sensitive observations in the pinned MAIL-07B run on testbox and publish only
redacted results with UTC times, source/vantage, candidate hashes and outcome.

| Area | Required observation / acceptance |
| --- | --- |
| Capacity/admission | Owner resize to at least 8 GiB, unchanged existing services, disk/inodes, current receipt identities |
| DNS | Both authoritative NS and external recursive resolvers: explicit A; AAAA NODATA after cache expiry; pilot MX/SPF/DKIM/DMARC; forward-confirmed PTR |
| Connectivity | From an external machine:25/465/587/993 reachable; approved outbound25 to controlled recipient MX; no provider restriction bypass |
| TLS | Public chain/name/expiry verified on465/587/993 and STARTTLS25; one controlled renewal updates all endpoints and survives guarded restart |
| Isolation | Private1587,143/110/995, scanner/cache/admin/policy ports inaccessible externally; IPv6 mail denied; existing web/Ghost/form paths unchanged |
| SMTP25 | Valid local recipient accepted; unknown local recipient rejected; unauthenticated third-party relay rejected before DATA |
| Submission |465/587 require valid auth and TLS;587 exposes no usable plaintext AUTH; invalid login and unauthorized sender rejected |
| IMAPS |993 valid login, invalid rejection, same mailbox folders/flags/messages retained |
| Limited abuse | At most configured threshold+one invalid attempt against a dedicated test identity, expiry/recovery and another identity unaffected; stop on unexpected global impact |
| Filtering | Controlled inbound valid messages show local SPF/DKIM/DMARC; a GTUBE message goes only to own pilot and is detected; never send GTUBE to recipient providers |
| Gmail emission | Actual controlled mailbox receipt, Inbox/spam location, full authentication headers and aligned SPF/DKIM/DMARC; SMTP250 alone insufficient |
| Yahoo emission | Same receipt/header/classification evidence from independent controlled account |
| Outlook/Hotmail | NOT_PROVIDED; no controlled account, no test and no deliverability claim |
| External reception | Owner sends from Gmail/Yahoo to pilot; verify native scanner results, IMAPS message and attachment digest; reply and observe both ends |
| Thunderbird | Owner executes ten-step graphical acceptance in thunderbird.md; protocol script success cannot substitute |
| Backup | Native selective snapshot, completed off-host export, recovery-mailbox restore and integrity comparison; no unrelated mailbox changes |
| Rollback | Owned ports/service/records reversible, messages/queues preserved, unrelated services healthy; record actual target exercise separately from lab evidence |

Use asohka as an external witness only after confirming it is outside the VPS
network. Limit the entire initial campaign to 12 outgoing and 12 incoming messages,
only the two privately supplied controlled recipients and pilot aliases. Record
per-message purpose/ID before sending; no unsolicited recipients or deliverability
stress test. Stop sending when a security defect, provider block, abnormal queue
or material delivery failure appears. Keep original EML privately; redact bodies,
recipient addresses, identifiers and credentials in public proof while preserving
authentication/route facts needed for review. Owner reports Inbox/spam classification
and observed receipt, not just an API or SMTP acceptance code.

IP reputation is NOT_VERIFIED. Check the official reputation service without
abusing public DNSBL resolvers; retain the result/time. Provider-specific TCP/25
policy is unresolved until actual account/product confirmation and approved
connectivity. No relay workaround is silently substituted for direct-MX autonomy.

Use MAIL_07B_INTERNET_QUALIFIED only after the actual external observations and
Thunderbird acceptance. An accepted missing Outlook test may be a documented
reservation; a critical exposure/security defect or blocked direct25 cannot be
hidden under the generic protocol successes. No public activation verdict is
inferred from retained MAIL-07AR laboratory evidence.
