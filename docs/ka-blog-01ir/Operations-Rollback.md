# Operations and rollback

**Prototype only: production installation is blocked.** Preserve current
production. Connector/Ghost operations must never call SMTP backup, restore,
restart or image replacement. Provider maintenance has a separate owner/window.

## Diagnostics and credentials

Inspect connector units/journal and smtp-link UID/mounts/rotated logs without
printing Ghost environment or secrets. Use existing independent WG health timer,
exact /32 routes, AllowedIPs and owned firewall digest. Do not authorize tunnel
SSH as a shortcut. Provider doctor/queue-age/account audit remain authoritative.
An active unit is not SMTP readiness; relay 250 is not actual inbox delivery.

Future SMTP rotation/revocation must use the integrated administrative transaction,
expected revision and request ID. Keep immutable verifier projection and completion
proof. Update only Ghost's secret/consumers, verify old credential fails and old
accounts work. Do not reset quotas by changing credential generation. No DKIM,
From or host identity change follows from rotating an SMTP password.

## Primary production rollback design

1. Restore exact previous Ghost disabled-SMTP config/secret reference and stop
   only smtp-link. Preserve Ghost content/database/secrets.
2. Stop only the new host connectors; retain event logs/hashes. No provider
   operation may run from a systemd/Compose consumer hook.
3. Through approved owner operations remove the new owned VPN flow/runtime and
   restore original profiles/runtime with the same keys/endpoints. Restart only
   VPN-owned units as needed. Verify diagnostics, denied application flow,
   unchanged defaults/forwarding/Docker/public services. Never flush nftables or
   hand-edit firewall ownership metadata.
4. Revoke dedicated SMTP identity through producer authority. Keep administrative
   history and DKIM material protected; retaining a disabled sender-only domain
   is sufficient containment and avoids unnecessary deletion.
5. Complete provider code/domain rollback is a separate cold provider-owner
   transaction restoring code receipt/runtime/config approval and coherent
   administrative state together. Preserve current queues/mailboxes; never replay
   an old full-mailbox backup over newer mail. This managed transaction is not yet
   qualified and remains a blocking gate.
6. If separately authorized DNS changes were applied, restore only approved prior
   TXT values after considering delayed/queued signed messages. Preserve MX/PTR
   and other senders.

## Isolated rollback evidence and limits

`isolation.json` proves the accepted original VPN runtime again permits diagnostics
while SMTP is denied; reapplying new flow restores transport. Keys, defaults,
forwarding and old VM neighbors are unchanged. Connector/sidecar restarts are
independent. `provider-rollback.json` separately proves revoked AUTH refusal while
old account works, cold restoration of old native policy/transport, original
operator config and native guards, with mailbox/alias identities preserved.
That fixture has no producer SQLite administration: it is not managed production
rollback proof.

Retained harness failures include missing original-runtime staging, premature
readiness observation and selecting a registry-projection candidate instead of
the canonical runtime pointer. Recovery uses `runtime-revision` and original
preimages; no production state or authorization was changed.

## Retention and resumption

Authoritative testbox run:
`/home/somanos/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01/`.
Keep it **resumable/pinned**, including private fixtures, synthetic keys, failure
logs, receipts and hashes. VM-only receipts are mirrored to testbox before pause.
Preserve the old VM/prior fixtures. No global Docker cleanup or real-run deletion.
Canonical artifacts tool source SHA-256:
`9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
Use repository `tooling/artifacts-cleanup` in preview mode. Explicit apply can
select only manifest-identified completed, unpinned, expired runs. No such deletion
is executed here. Do not reboot the VM without checking testbox evidence first.
