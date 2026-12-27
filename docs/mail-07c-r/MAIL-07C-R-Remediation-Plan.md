# MAIL-07C-R — Minimal remediation plan awaiting approval

**Mandatory stop: no production change is authorized by this document.** The owner must validate the diagnosis and this scope before R5. Source, reference evidence and read-only probes are ready for review.

## Proposed change

Restore the transient kernel hostname to the already-configured static and professionally approved name:

```sh
sudo hostnamectl --transient set-hostname vps-c5f4cd75
```

This command has **not** been executed. It changes a host-wide runtime attribute, not a domain, PTR, SMTP EHLO, DNS record, certificate, software image or mailbox configuration. `/etc/hostname` already contains that name and is not to be edited. No daemon or container restart is planned. Do not rewrite the activation receipt, prepared state, seals or identity guard to accept drift.

## Alternatives in the required preference order

1. **Restore qualified configuration — selected:** align the transient name with unchanged static/approved identity. No code change or new release required.
2. Existing compatible correction: no relevant deployed correction is evidenced; the host guard works as designed.
3. Local code/approval rebind: not selected. Supporting a deliberately renamed host would require a separately designed, authorized and qualified identity transition, not editing an immutable receipt.
4. Architectural evolution/Ox-OS migration: unnecessary for this incident and explicitly excluded. The separate OX-LC-01 application transition remains separate.

## Files and units concerned

No production file replacement is proposed. Read and preserve `/etc/hostname`, current transient name, machine/storage binding, approval/config/prepared metadata, deployed source manifests and units in a private verified pre-change record. Never export credentials or message contents into Git. Keep raw existing failure journals and historical backups intact.

The only jobs to execute are the existing SMTP backup and monitor, through their own units/timers, plus off-host verification and isolated restoration. The SMTP daemon, firewall, private connector, Oxy-form and other applications must remain running. No dependency, OnFailure, timer schedule, quota, mailbox, certificate or public listener change is in scope.

## Risks and abort conditions

- The transient hostname is global: inventory any other host-bound approvals before the change, and confirm the selected name equals the existing static name and approved receipt. Containers retain their own UTS names; still verify neighbouring applications and host agents before/after.
- The precise source of the transient rename is not established by the retained journal. Check for DHCP/cloud-init/administrative reassertion and observe a normal network lease renewal or equivalent isolated persistence test. Do not force a network restart or reboot on production for this test.
- Passing the host guard does not prove the entire backup pipeline. Any additional native refusal stops escalation; preserve its sanitized code and investigate rather than changing identity seals or bypassing backup gates.
- Do not clear stale warnings until a new snapshot and sealed export actually exist. Do not lower the 26-hour threshold, disable timers or reset failed state to produce a nominal-looking dashboard.

## R5 execution, only after explicit validation

1. Capture and checksum a fresh private pre-change metadata/configuration snapshot, the host names, role IDs/StartedAt/image IDs, queues and existing backup inventory. Verify that snapshot before mutation. Preserve the current diagnostic evidence.
2. Confirm all binding checks except hostname still match and source hashes remain unchanged. Review other host-bound consumers.
3. Apply only the transient-hostname command above. Verify static/transient names, the UID-1000 native host guard, unchanged approval/source/configuration fingerprints, SMTP/IMAPS and neighbouring services.
4. Start the existing backup unit. It retains its native locks and copies all current non-deleted mailboxes; do not reduce the inventory to the original three or delete later entries. No SMTP role recreation is permitted.
5. Validate complete native snapshots, ciphertext receipt/hash and inner manifest through the existing off-host pull/recovery mechanism. Decrypt only in the authorized private recovery environment, not into public reports.
6. Observe nominal monitor completion and its next **actual timer** invocation. Observe a successful **actual daily backup timer** firing and the existing off-host timer, not only manual starts. A scheduling change is not part of this approval.
7. Perform actual selective restoration in an isolated environment, with message bytes/flags/internal dates/permissions compared privately and only counts/equality receipts exported. Preserve historical snapshots.
8. Complete the R6 matrix and issue a production verdict only from those results.

R6 concurrency, forced timeouts, deadlock/interruption and failure-alert scenarios must run in an isolated environment with pinned sources and controlled copies. Do not hold production locks or stop a consumer to simulate failure. The original monitor and backup scripts are already qualified reference code, so changing them is not required to restore the nominal state.

## Rollback

If the hostname restoration causes an independent host-agent regression, record evidence then restore only the pre-change transient value:

```sh
sudo hostnamectl --transient set-hostname oxymot-fr
```

The prior mail host-guard failure will then recur; report that explicitly. Do not pretend rollback repairs backups. No SMTP mailbox, queue, identity, encrypted archive, certificate, image or application data is restored or deleted. Keep any newly created valid backups. The static hostname remains untouched throughout.

A full VPS restore, mail-stack restart, deployment upgrade, blanket chmod, artificial backup manifest, approval rebind, DNS change or Ox-OS migration is not authorized by this plan.
