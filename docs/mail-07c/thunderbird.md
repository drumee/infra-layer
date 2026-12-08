# Production Thunderbird acceptance

Account: **contact@oxymot.fr**. No security exception is required or permitted.

| Setting | Incoming | Outgoing |
| --- | --- | --- |
| Server | mail.oxymot.fr | mail.oxymot.fr |
| Protocol | IMAP | SMTP |
| Port | 993 | 465 |
| Security | SSL/TLS | SSL/TLS |
| Authentication | Normal password over TLS | Normal password over TLS |
| Username | contact@oxymot.fr | contact@oxymot.fr |

Alternative SMTP: 587, mandatory STARTTLS. Use the existing private password; never
paste it into chat or a report. Retrieval/rotation instructions are in operations.md.

Owner-only recipe (one normal conversation is sufficient):

1. Connect and open the IMAP Inbox without a certificate warning.
2. Send one message to a controlled address and check its actual receipt.
3. Reply from that address and open the response in Thunderbird.
4. Include an attachment in each direction and open both received files.
5. Confirm the sent message is present in Sent/Envoyés and persists in IMAP.

**Status: PASS — owner-confirmed production manual acceptance, 2026-12-08.**

The owner reports completing all five checks successfully: IMAPS connection, send,
reply receipt, attachments in both directions and the Sent folder. This is an owner
attestation of the actual Thunderbird recipe, not an agent-observed GUI test.
The owner confirmed the production certificate warning is corrected. The earlier
pilot Thunderbird recipe passed; neither that result nor SMTP/IMAP scripts substitute
for this production manual recipe. No client version or operating system is invented.
