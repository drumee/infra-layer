# Production runbook — HOLD

**Not executable for this prototype.** Do not install the SDK overlay, account,
Ghost override or flow policy. Development/audit/isolated tests alone are
authorized. No complete candidate has passed integrated qualification.

## Blocking producer contract

The frozen producer at `b59220b9bac5e2f0ea6e465c05b64c7446087f59` adds two
controls beyond the native SDK guards:

1. `profiles/mail/consumer.cjs` verifies every one of the **58 SDK files** against
   `infra-source-lock.json` at each API acquisition. A seven-member prototype
   overlay fails `MAIL_INSTALLED_MEMBER_MISMATCH`. Do not edit the lock ad hoc or
   skip the verifier. A targeted acquisition needs an exact versioned receipt.
2. `profiles/mail/admin/main.py` owns desired/applied revisions, request IDs,
   verifiers and their SQLite-backed projection. The old model accepts only
   local-domain grants and omits the new quota fields. Direct native registry
   activation bypasses that authority and can cause `MAIL_INTEGRITY_FAILURE`.
   Production has this administrative database. Do not delete, reinitialize,
   hand-edit or silently import over it.

The prototype `provider.cjs` now refuses managed or incompletely bootstrapped
targets before native projection. Its standalone enrollment/account/revoke
successes do not prove compatibility with the production authority.

## Minimal integrated follow-up

- Keep the byte connectors and exact /32 typed flow; do not broaden routes,
  Docker, source ACLs or TLS trust to solve the integration issue.
- Extend the existing producer-owned administrative model, CLI and bridge with
  explicit sender-only grants and quota fields. Keep receiving-only mailbox/alias
  validation and existing host/storage/authorization guards.
- Journal creation, restriction changes, rotation and revocation through existing
  request-ID/revision/reconcile mechanisms. Never project around the authority.
- Version the exact targeted SDK receipt and changed producer files in the proper
  repositories; qualify acquisition/refusal of altered bytes, administration,
  doctor, encrypted backup, off-host copy and actual isolated restore together.
- Qualify concurrency/interruption/reconcile and restoration of both code receipts
  and coherent administrative state. Check historical checkpoint reader
  compatibility; a new source lock alone does not qualify older backup recovery.
- Test production-shaped professional authorization, not only acceptance-mode
  fixtures. Preserve OX-ID-01 host bindings; no hostname/authorization migration.
- Submit that exact integrated candidate, hashes, maintenance impact and rollback
  for reception. No global Infra Layer/Ox-OS update or npm publication is implied.

These adaptations are **not implemented or qualified** in this delivery.

## Proposed ordered deployment after integrated reception

1. Revalidate MAIL closure, exact SDK/producer receipts, professional approval,
   admin revision/no pending operation, roots, mounts, queues, current backup/
   integrity/restore evidence and rollback storage.
2. Refresh addresses, routes, listeners, nftables, Docker bridge, free UIDs,
   neighbors and real MAIL/WG timer results. Retain KVM access. Python/Node/WG
   already exist: no global APT update/new provider is required by the connector.
3. Confirm replies at `contact@somanos.com`, an authorized real test inbox and
   final authoritative DNS. Stage exact files and privately back up owned configs,
   receipts, approvals and administrative metadata using provider-owned procedures.
4. Perform only the separately approved SMTP-owner maintenance window. Native
   sealed runtime/domain transitions require all provider writers stopped and can
   recreate stopped containers. Preserve spool/storage/keys/mailbox identities;
   never attach this action to Ghost's lifecycle.
5. Enroll sender-only domain, local RSA2048 Somanos DKIM key and exact restricted
   account through the integrated authority. Prove normal administration, doctor
   and backup before proceeding. No new receiving domain or MX.
6. Publish only separately authorized public TXT changes; wait and verify
   authoritative SPF/DKIM/DMARC answers. Do not invent a DKIM public-key value.
7. Stage root-owned host profiles/code/units, dedicated UIDs, 0750 UDS directory
   and 0660 socket. Run `systemd-analyze verify` before daemon-reload. Units remain
   independent: no provider/Ghost/VPN Requires or PartOf.
8. Use the original runtime's owned stop/firewall-down operations before the
   explicitly approved VPN policy-only transition on both peers. Preserve keys,
   endpoints, original profiles/receipts. Validate exact nft batch, install new
   typed flow, then start firewall/tunnel and its own health timer. Do not forge
   digest files or alter unrelated tables/default routes.
9. Start only the two host connectors. Observe actual SMTP readiness; systemd
   `Type=simple` is not a readiness signal. Use a bounded readiness wait.
10. Install Ghost-only secret and reviewed Compose overlay. Validate rendered
    config privately; recreate only Ghost and smtp-link, never MySQL or SMTP.
    Recreate smtp-link when Ghost's network namespace changes. Keep public
    registrations/newsletters/comments/payments disabled.
11. Execute T01–T30 plus isolation tests. Use an authorized Ghost reset/invitation
    workflow and recipient. Record relay acceptance, remote acceptance, actual
    receipt/placement, Authentication-Results and delay separately; redact tokens.
12. Observe real subsequent MAIL/WG timers/copy integrity. Restore a newly produced
    backup in isolation; confirm unchanged public identities/neighbors. Issue a
    production verdict only after reception, retaining any reboot reservation.

None of these production installation steps was executed in KA-BLOG-01IR. A
failed gate leaves disabled Ghost SMTP and diagnostic-only VPN policy in place.
