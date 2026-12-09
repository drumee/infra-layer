# Administration and provisioning boundaries

Use the existing Debian operator: `bin/drumee-ctl --profile mail`. Its exact
MAIL-03 command reference is `docs/mail-03/cli.md` in the paired distribution.
No webmail or administration UI is needed or exposed.

1. Prepare an immutable service specification with the approved domains, one
   DKIM key/selector per domain, listener/source allocations, image digests,
   owner-marked storage and protected TLS/secret sources. Use the existing
   `planMailService` / `prepareMailService` and distribution workflow. Laboratory
   `acceptance:true` is forbidden as a production shortcut.
2. Read `mail status --config FILE --json`. Once adopted, SQLite is authoritative;
   bootstrap JSON is not an administrative interface. All changes require
   `--execute`, current `--if-revision` and a fresh UUID `--request-id`.
3. Use `mail mailbox create ADDRESS --quota-bytes N`, password via a protected
   read-only FD3..128. Passwords never go in arguments, environment or Git.
   Use `mailbox enable/disable --scope receive|imap|submission|all` for separate
   rights. Disable preserves messages. Delete tombstones; purge is a separately
   fenced backup-verified destructive maintenance operation, not normal deletion.
4. Use `mailbox password` / `account password` with a new protected FD for
   rotation. Generation barriers invalidate affected sessions; unrelated sessions
   remain usable. Use `mailbox quota --bytes N`; lowering below use reports
   over-quota without deleting mail. Native APPEND refuses over quota and LMTP
   temporarily defers accepted mail in the persistent spool.
5. Create one SMTP-only account per application with exact `--envelope-from`,
   `--header-from` and `--dsn-mailbox` grants, then explicitly enable it. Allocate
   each connector source explicitly, preferably /32, with no inherited trust of
   all Docker networks. Keep credentials and policy/control mounts out of apps.
6. Use `alias create ADDRESS --mailbox UUID|ADDRESS` for local aliases. External
   forwarding is unsupported. Do not edit socketmaps or bootstrap files to
   circumvent the administrative authority.

Live domain add/delete and external forwarding are missing. Initial two-domain
provisioning is demonstrated, but a safe domain lifecycle needs an integrated
transport/registry/DKIM generation procedure with queue and alias dependencies.
Do not silently remove a domain, keys, quota state, queue or tombstones.

Observe queue count/oldest age, free bytes/inodes, quota usage, certificate expiry
and authentication failures with the existing observer. Investigate abnormal
growth with protected `postqueue -j`; do not log bodies, passwords or private keys,
or blindly delete/replay accepted deliveries. TLS renewal uses existing
`rotateMailTLS` / `reconcileMailTLS` with validated SAN/chain/key and a retained
previous generation. Public certificate issuance and automation remain unqualified.

Use MAIL-05 distribution checkpoint/restore procedures for a verified cold backup;
retain spool, registry, stable mailbox identities, keys and operation journal
together. A mailbox-only restore is not newly qualified here and must not overwrite
other boxes or revive stale passwords. Never copy a live Maildir/SQLite/spool and
declare it a consistent backup. Existing boxes and checkpoints were not migrated.

Canonical evidence maintenance (on each execution host):

```sh
python3 artifacts.py verify infra-layer MAIL-07A qualification-20261205
python3 artifacts.py update infra-layer MAIL-07A qualification-20261205 --pinned yes
python3 artifacts.py retention infra-layer --lot MAIL-07A --days 180
python3 artifacts-cleanup --project infra-layer --lot MAIL-07A
```

Unpin uses `--pinned no`; required evidence/backup protections must still be
resolved separately. Preview is default. `--apply` only deletes manifest-eligible,
completed expired runs, never active/resumable or protected runs. Do not test
cleanup deletion on this real qualification. Existing canonical synthetic tests
remain the cleanup test method; no weaker consumer cleanup implementation exists.
