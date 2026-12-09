# Published mail-client autoconfiguration

Owner-authorized deployment on 2026-12-09; static HTTPS publication only. The existing
mail package, accounts, credentials, DNS, mail listeners and website release roots
are unchanged. Only Nginx was validated and gracefully reloaded.

## Public URLs

Primary Thunderbird discovery:
`https://oxymot.fr/.well-known/autoconfig/mail/config-v1.1.xml`

Additional explicitly requested path:
`https://oxymot.fr/autoconfig/mail/config-v1.1.xml`

Both serve exactly config-v1.1.xml as application/xml over the existing public
website certificate. HTTP requests redirect to the canonical HTTPS URL without
propagating query arguments. Access logging is disabled on these exact discovery
paths because clients may include an emailaddress query. No account lookup occurs;
the same public XML is returned regardless of that argument.

The published configuration covers oxymot.fr: IMAP mail.oxymot.fr:993, SMTP
mail.oxymot.fr:465, implicit TLS and the complete email address as username.
`password-cleartext` is the autoconfig format's normal-password authentication value,
used inside required TLS; no password is published. It does not activate a cleartext
mail listener. The XML does not create mailboxes or change credentials.

References: [Thunderbird discovery URLs](https://github.com/thunderbird/autoconfig/wiki/The-autoconfig-file)
and [file format](https://github.com/thunderbird/autoconfig/wiki/Autoconfig-file-reference).
No autoconfig DNS hostname, SRV record or new certificate was introduced. No Outlook,
Apple Mail or mobile autodiscovery result is claimed.

## Installation and ownership

Public XML: `/var/lib/infra-mail-autoconfig/config-v1.1.xml`, root-owned0644 in a
root-owned0755 directory, outside both website pull/update release roots.

Only two owned snippets are included in the existing oxymot.fr/www.oxymot.fr vhost:

- `/etc/nginx/snippets/infra-mail-autoconfig-http.conf` in its HTTP server.
- `/etc/nginx/snippets/infra-mail-autoconfig-https.conf` in its HTTPS server.

Exact-location matches preserve unrelated routes and the existing hidden-file denial.
GET/HEAD serve XML; POST is refused. No webmail or administrative interface is exposed.
No SMTP/IMAP process was restarted and no provider message was generated.

`deploy.py` is the bounded root deployment driver. Stage its XML/snippets and the
script in a private canonical execution run, then invoke with `--run-dir`. It refuses
existing owned files, validates the XML and existing Nginx configuration, retains the
previous site/configuration metadata, performs guarded atomic writes and reloads
Nginx after a successful configuration test. On apply/test/reload failure it restores
the previous site and removes only its own unchanged new files. It is not a general
updater and must not be blindly re-executed against an existing installation.

The initial execution inherited umask077 for the public directory; its mode was
corrected to0755 before public acceptance. The checked-in driver explicitly sets the
public directory mode, while execution artifacts remain private. The original
execution driver and corrected reproduction source are both retained as evidence.

## Verification

External witness connected to the public IPv4 with TLS name/chain verification:

- Both HTTPS paths: HTTP200, application/xml, exact SHA256 and parsed XML.
- A synthetic emailaddress query does not alter the returned XML.
- HTTP redirects to HTTPS without propagating the query.
- POST refused and an unapproved hidden discovery path remains denied.
- Public website root still returns HTTP200.

XML SHA256: `a553b08d1d140854de66ae0cd3eea175e25473727fa2f091ad2e3f3d6383d190`.
No Thunderbird GUI autodiscovery test is claimed. For the next actual account setup,
Thunderbird can retrieve the file using the entered oxymot.fr address; the account
must already exist and the user still supplies their password.

## Rollback and upkeep

Remove only the two exact owned include directives from their respective servers,
validate with `sudo nginx -t`, then gracefully reload Nginx. Preserve unrelated edits;
do not overwrite a later site revision with the old full-file backup. If validation
fails, restore the immediately preceding file before any reload. Keep the owned
snippets/XML until the rollback is validated; never delete mail data, secrets or DNS
records as part of this publication rollback.

If the website vhost is regenerated in future, retain these two explicit includes.
Website content pull jobs do not own this publication directory. Review the XML when
mail service names, TLS modes or ports change. Other mail domains need their own
explicit publication; this file does not advertise unprovisioned domains.

Evidence is pinned on testbox:
`/home/somanos/artifacts/infra-layer/MAIL-OPS/autoconfig-20261209/`.
The VPS private run uses the same suffix under `/home/debian/artifacts/`. Retention
uses the unchanged canonical Infra Layer artifact tool; no automatic deletion is run.
