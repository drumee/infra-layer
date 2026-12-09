# Thunderbird reference-client acceptance

This card becomes usable only after the pilot is authorized, installed, public
DNS/PTR/certificate checks pass and the owner receives the password securely.
The pilot account is now installed and protocol access is verified. Internet
exchange still awaits pilot MX/PTR; actual Thunderbird GUI acceptance is pending.

| Parameter | Value |
| --- | --- |
| Email / full login |test@pilot.oxymot.fr |
| Incoming protocol/server | IMAP / mail-pilot.oxymot.fr |
| Incoming port/security |993 / SSL/TLS |
| Outgoing server |mail-pilot.oxymot.fr |
| Preferred outgoing |465 / SSL/TLS |
| Alternative outgoing |587 / STARTTLS required |
| Authentication | Normal password, only inside validated TLS |
| Password | Private handoff; never enter it into Git, PR comments or evidence logs |

Use manual configuration if autodetection suggests the existing OVH account or
an incorrect hostname. Do not accept a lasting certificate exception, use an
IP as server name, select unencrypted authentication or enter the old provider's
credentials. Check full username independently for IMAP and SMTP.

Owner recipe, recording Thunderbird version/OS and actual outcomes:

1. Add the new pilot account with the above manual parameters.
2. Connect to IMAP, verify the certificate's mail-pilot hostname and public trust.
3. Send a uniquely labelled synthetic message to one approved controlled recipient.
4. Reply from that external account and observe the reply in the pilot Inbox.
5. Send/receive a small synthetic attachment; compare its prepared SHA256.
6. Create a folder named `Pilot acceptance`.
7. Move a received message into it and verify its content/flags.
8. Check Copies & Folders: Sent uses this IMAP account's Sent folder; send another
   message and confirm the stored copy. SMTP delivery alone does not populate Sent.
9. Close/restart Thunderbird without reconfiguring the account.
10. Reopen Inbox, Sent and the new folder; confirm persistence and read the attachment.

Report each step PASS/FAIL, observed folder/placement, version and time. Screenshots
must redact passwords, tokens and unrelated mail. Preserve private original EML
headers separately for authentication checks; changing a redacted signed message
invalidates a fresh DKIM verification of that redacted copy.

A Thunderbird binary exists on the preparation workstation, but this session has
no native GUI control surface for a real recipe. The owner performs these steps.
Python SMTP/IMAP tests are reported separately and never labelled Thunderbird PASS.
A complete Internet verdict cannot silently replace this owner acceptance with
protocol-only observations.
