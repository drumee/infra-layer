# Standard SMTP / IMAP client configuration

Use the **approved deployed mail FQDN** in both fields; `mail.example.test` below
is a placeholder, not a published service. The professional deployment is not
activated. Use a valid hostname certificate and the normal client trust store;
the laboratory private CA is only for the isolated fixture.

| Setting | Value |
| --- | --- |
| IMAP server | mail.example.test |
| IMAP port | 993 |
| IMAP security | Implicit TLS; minimum TLS1.2 |
| SMTP server | mail.example.test |
| SMTP port | 465 preferred, or 587 |
| SMTP security | Implicit TLS on465; mandatory STARTTLS on587 |
| Human username | Full primary mailbox address |
| Application username | Explicit provisioned SMTP account ID |
| Authentication | Password over validated TLS (SASL PLAIN/LOGIN); no OAuth2 implementation claimed |
| Sender | Address explicitly granted to that identity |
| POP / clear IMAP | Not available;110/143/995 closed |

Enable mailbox submission explicitly; creating a mailbox does not enable it.
An alias is not an IMAP username. SMTP application identities have no IMAP rights.
Configure Thunderbird, Outlook editions supporting standard IMAP/SMTP, Apple
Mail and Android/iOS clients with these fields. **None of these GUI clients was
tested**; Python standard SMTP/IMAP protocol clients were used. No Exchange,
ActiveSync, autodiscovery, push-mobile, contacts or calendar support is claimed.
Applications use host, private port, mandatory STARTTLS, distinct account/password,
validated server name and explicit From/envelope grants. A local SMTP250 transfers
queue responsibility; it is not proof of final mailbox delivery.
