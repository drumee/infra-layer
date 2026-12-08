# Operational incident register

These accepted delivery reservations do not block MAIL-07C development closure.
Owner: Oxymot mail administrator. No resolution date or provider commitment is invented.

| ID | Status | Evidence / impact | Next action and closure condition |
| --- | --- | --- | --- |
| MAIL-OPS-01 | OPEN — accepted | Yahoo TSS09 rejects 15.235.100.230 at MAIL FROM. Three historical pilot trials; no production-domain Yahoo trial. DSNs observed. | Owner submits prepared support request; retain ticket reference. New bounded trial only after support resolution indication or explicit owner request. Close after documented resolution and actual controlled receipt; no IP/identity/relay bypass. |
| MAIL-OPS-02 | OPEN — accepted | Production Gmail message received in spam; owner reports SPF/DKIM/DMARC PASS. Actual Gmail reply received in production IMAPS with trusted local authentication PASS. | Review legitimate low-volume operation and provider feedback. No artificial warming/traffic. Record future owner-observed placement; no inbox guarantee. |
| MAIL-OPS-03 | OPEN — accepted | Production Drumee account is Zoho-hosted, per owner; message received in spam, SPF/DKIM/DMARC PASS. Historical pilot inbox result is separate. | Owner checks Zoho policy/placement and legitimate correspondence; document any change. Do not equate transport acceptance with inbox placement. |
| MAIL-OPS-04 | OPEN — not tested | No controlled Outlook/Hotmail mailbox available; no receipt or authentication claim. | Owner supplies a controlled account and authorizes a bounded test when desired. |

Other scope limitations: external forwarding deferred, short cold domain maintenance,
and Oxymotion/Ghost business-flow cutovers not performed. These do not imply a new
feature commitment in this closure. Full production Thunderbird manual acceptance is
tracked in thunderbird.md, separately from delivery incidents and the successful pilot.
