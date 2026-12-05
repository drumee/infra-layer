# Standard client settings

Replace `mail.example.test` with the approved certificate's mail hostname.

| Setting | Value |
| --- | --- |
| IMAP server | mail.example.test |
| IMAP port / transport | 993 / implicit TLS |
| SMTP server | mail.example.test |
| SMTP preferred port / transport | 465 / implicit TLS |
| SMTP alternative | 587 / mandatory STARTTLS |
| Login | Complete mailbox address, e.g. user@example.test |
| Authentication | Normal password (SASL PLAIN/LOGIN), only inside validated TLS |
| Certificate checks | Mandatory trusted issuer, peer hostname and validity |

Use the same mailbox account for reception and submission, with the corresponding
scopes enabled. Do not configure POP3, IMAP143, SMTP25 for client submission, or the
private application listener. SMTP-only application IDs cannot open IMAP mailboxes.

These protocol settings apply to Thunderbird, Apple Mail, standard Android/iOS
clients and Outlook versions supporting ordinary SMTP/IMAP accounts. No individual
GUI client is claimed tested; qualification uses standard SMTP and IMAP libraries.
