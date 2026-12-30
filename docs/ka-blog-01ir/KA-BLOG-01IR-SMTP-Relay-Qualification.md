# KA-BLOG-01IR — Development and qualification report

**Verdict: `KA_BLOG_01IR_BLOCKED`.** The requested
`KA_BLOG_01IR_CANDIDATE_QUALIFIED` is **not issued**. Private byte transport and
the standalone sender-only prototype pass isolated tests, but a complete candidate
compatible with the frozen MAIL acquisition/administrative contracts has not been
qualified. No deployment approval is requested for this prototype.

## Delivered and demonstrated

- Read-only audits of both VPS, effective Postfix `/config`, Ghost 6.85.1,
  Nodemailer 10.6.7, Docker networks, restrictions, certificate and VPN.
- Bounded unprivileged byte connectors, Unix peer-credential isolation, numeric
  loopback/private routing and end-to-end STARTTLS with explicit trusted TLS name.
- Separate typed VPN flow extension: accepted original runtime unchanged, exact
  /32s, no general routing/NAT or Docker network exposure.
- Native sender-only domain/grant/quota prototype, exact author identity,
  independent revocation and preservation of old receiving domains/identities.
- 450 passing Node unit tests and 12 pure policy tests; actual isolated kernel,
  native SMTP/DKIM controlled delivery, negative TLS, restart and rollback proof.
- A fail-closed guard preventing the standalone helper from operating against a
  managed producer target.

## Blocking integration finding

Production has
`/srv/infra-mail-pilot/service/durable/operator-state/admin/registry.sqlite3`
(confirmed read-only). The frozen producer at
`b59220b9bac5e2f0ea6e465c05b64c7446087f59` verifies its 58 SDK members against
`infra-source-lock.json`. Seven prototype members differ and are rejected with
`MAIL_INSTALLED_MEMBER_MISMATCH`. Separately, its model accepts only local-domain
account grants and omits quota fields during projection. Direct native account
activation bypasses its journal and can yield `MAIL_INTEGRITY_FAILURE`.
The incompatibilities were reproduced without changing the original producer,
receipt, journal or production. The native guard is not the failed component.

Hand-editing a receipt, skipping verification, deleting/reinitializing the
journal, creating a fake receiving domain/mailbox or broadening relay permissions
are unacceptable remedies. The [runbook](Production-Runbook.md) specifies the
minimal producer-owned adapter and integrated acquisition/administration/backup/
restore/rollback qualification needed next. These adaptations are not implemented
or qualified. This prototype is not a deployable complete candidate.

## Production and editorial state

Ghost remains on disabled SMTP. No password/account, Somanos DKIM key, DNS TXT
change or VPN application grant was installed. Public identity, MX/PTR/EHLO/TLS,
mail data/queues, hostnames, Docker networks, routes, timers and support services
are preserved. No production reboot, global upgrade, provider restart, WireGuard
change, CRM operation, PR merge, npm publication, newsletter or real email occurred.

The author confirms From `contact@somanos.com` and one Gmail test address,
retained privately. Reply reception needs explicit confirmation. No Outlook/Yahoo/
Zoho test inbox was authorized. Actual Ghost reset, external delivery, public
SPF/DKIM/DMARC and inbox placement remain future reception tests. No editorial
content, translation, newsletter or public signup is introduced.

## References, evidence and next reception

See [T01–T30 matrix](Qualification.md), [architecture](Architecture.md),
[security/DNS proposal](Security.md), [operations/rollback](Operations-Rollback.md)
and the exact source/archive handoff `delivery.json`. Branch:
`feat/ka-blog-01ir`. This development reference is not an accepted production
candidate. PRs #50/#52 remain draft/unmerged; no automatic Ox-OS integration.

Authoritative private run: **testbox**,
`/home/somanos/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01/`.
It remains resumable/pinned. Failure logs accompany successful receipts; VM-only
proofs are mirrored to testbox. Synthetic fixture secrets and message content are
private and excluded from Git/archives. No full VPS reboot occurred; persistence
after a full reboot is not inferred from service restart.
