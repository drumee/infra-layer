# MAIL-08G — Rollback proposal and gates

Status: not executable until full target recovery is qualified and received.
No rollback operation has been run on production during G1.

Preserve the old real producer directory, exact 58-member SDK receipt, original
host authorization, unit/helper bytes and metadata, runtime image digests, protected
secrets and all historical exports. A new release must be independent.

For functional reversal, use the received new CLI with fresh revision/request IDs:
revoke/remove only the new application identity, retire its sender-domain catalog
entry, and request schema down after live schema-2 features are absent. Do not edit
SQLite or remove tombstones/audit history. Do not touch receiving mailboxes.

Code rollback is a separate gate. Prove the old reader/runtime accepts the resulting
authority and markers on an equivalent six-role fixture. The existing recovery
marker refusal remains intact. A schema down alone does not prove old-code recovery.

Never restore a pre-window global SQLite/Maildir/spool snapshot over later live
data. MAIL admitted after the baseline and SMTP-accepted queued messages must
survive. On a failure requiring storage recovery, close admissions, retain current
state and queues, stop only MAIL-owned writers using the approved provider workflow,
and preserve a post-failure rescue copy before further action. Restore only through
a received path with compatible readers and valid target/storage authorization.
Retain both original and newer data until reconciliation is proven. If that path
is unavailable, stop and escalate; do not reset the registry or bypass fences.

After recovery, restore reviewed entry-point targets and metadata, reload systemd
if necessary, resume the approved monitor and verify six MAIL roles, queue continuity,
SMTP/IMAPS, unchanged public identities, timers and neighboring services. No host
reboot, Docker prune, DNS edit, Ghost operation or VPN restart is implied.

The existing selective backup was genuinely restored during G1, but lacks full
authority/queue coverage. The native full checkpoint rejects the present ordinary
directory layout. These are blocking prerequisites for this procedure, not waivers.
