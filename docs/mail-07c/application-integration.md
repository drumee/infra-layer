# Application integration

The production Oxymot HTTP endpoint was exercised through its actual backend:
HTTPS200, private authenticated STARTTLS, one message retrieved through IMAPS.
The duplicate is suppressed and an invalid recipient-injection field returns400.
No external SMTP relay appears in the qualified path. The sender and destination
are both contact@oxymot.fr; the supplied contact address remains Reply-To.

The existing immutable application image/business code is unchanged. The retained
canonical previous revision is dfd68d908337c69ae0d23cfae6cdd35033e8b5212af2022de2ee5a1ff7f8bc5a;
production revision is be39cd798169299510a2c948b4ab67d60512cee130dce270e4da2551e102330e.
See the protected target form-rollback-reference.json for the exact previous path.

`production/form-config.py` reproduces the configuration edits using the existing
secret imports. Run it as oxyform, then validate/preflight through the existing
minimal-application operator. Before activation, provision the distinct native SMTP
principal and safely align its credential with the existing imported submission
secret. Do not copy secret values into command arguments. Preserve declared public
artifact modes using child operator umask022; secret projections remain0600.
Do not authenticate SMTP every two seconds for health; use the native HTTP probe.

## Oxymotion, Ghost and independent clients

Neither Oxymotion nor Ghost was switched or business-flow qualified in this lot.
For each application, allocate its own exact private /32 client identity, approved
sender and DSN mailbox, native SMTP principal and secret reference. Validate the
application's actual source before granting a host bridge path. No Docker subnet
is implicitly trusted. Do not reuse the Oxymot principal for other applications.

Standard transport parameters for an authorized client on the native private network:

| Parameter | Value |
| --- | --- |
| SMTP endpoint | 10.77.7.254 |
| Port | 1587 |
| TLS | Mandatory STARTTLS, verify chain and mail.oxymot.fr name |
| Authentication | Dedicated application username and securely injected password |
| From | Explicitly granted envelope and header identity |
| Recipient | Approved real recipient |

Map these values to the application's existing SMTP settings; do not modify business
logic or claim a business flow from a transport adapter test. The Oxymot bridge proxy
is specific to its exact source, not a general externally accessible relay.
