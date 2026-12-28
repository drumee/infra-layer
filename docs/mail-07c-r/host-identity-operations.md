# Host identity migration — candidate operating contract

This one-shot Linux/root coordinator is separate from application lifecycle and from the installed legacy SDK. It has a generic transaction engine and an explicitly registered `mail-professional-v1` metadata adapter. Any host satisfying that qualified v1 contract can use the adapter; no host/domain allowlist or Oxymot special case exists. Other authorization formats require their own reviewed adapter and qualification. This is not a universal OS provisioning or remote attestation API.

## Identity and trust boundaries

Four identities remain distinct:

1. Machine continuity: original machine ID, deployment root device/inode, Docker version, filesystem UUID and available cloud-instance/DMI corroboration.
2. System naming: effective kernel name, `/etc/hostname`, unchanged network aliases in `/etc/hosts`, and a scoped cloud-init policy drop-in.
3. Public network/service identity: SMTP hostname/EHLO, domain/PTR/DNS, certificates, keys, mail accounts and transport/registry identity. The coordinator does not modify these.
4. Maintenance authorization: the original protected v1 receipt and a separately approved successor linked by the protected plan, grant, journal and consumption ledger.

Identifiers and hashes alone do not prove machine authenticity. Independent administrative review and protected local root authority are mandatory. The threat model trusts the machine's root administrator and the existing Docker/deployment administrator; it does not defeat hostile root, a full OS clone, deleted administrative ledgers or compromised cryptographic trust. No asymmetric signature is claimed for the existing receipt or the local grant. No signed registry is edited.

The runtime consists of exactly four allowlisted files. Run it from a root-owned, non-writable release directory with Python `-I -B`. Its digest covers all four files; extra files or bytecode invalidate the inventory. Legacy source executes only after dropping to the deployment UID/GID. Root does not import service-owned JavaScript.

## Profile, plan and independent grant

The profile is a root-owned, regular, single-link, non-writable JSON file. Its exact fields are:

```json
{
  "contract": "drumee.host-identity-profile/1",
  "adapter": "mail-professional-v1",
  "id": "qualified-mail-host",
  "configuration": "/srv/qualified-mail/config.json",
  "producer": "/opt/qualified-mail/debian/profiles/mail",
  "state": "/var/lib/drumee-host-identity",
  "uid": 1000,
  "gid": 1000,
  "hostname_file": "/etc/hostname",
  "hosts_file": "/etc/hosts",
  "cloud_dropin": "/etc/cloud/cloud.cfg.d/99-drumee-host-identity.cfg"
}
```

The root state directory must already exist, mode 0700. Paths must be canonical, without symlink traversal. The profile does not select arbitrary executable plugins. Use deployment-specific paths/UIDs established by audit, not this example verbatim.

`cli.py plan --profile PROFILE --target NEWNAME --request-id UUID --out PLAN` is read-only except for its private plan output. The plan includes the exact old authorization/config/prepared bytes and attributes for recovery, code/source hashes, scope, current and target names, stable bindings and cloud configuration policy hashes. It is sensitive and must not enter Git or a public report. Root/deployment ownership is checked; source inventory and native read-only preflight remain required.

An independent administrator reviews that plan and creates a root-owned mode-0400, single-link JSON grant. The coordinator has **no grant-minting command**. The qualification harness issues synthetic grants only inside its asserted disposable VM. Required fields:

```text
contract = drumee.host-identity-approval/1
approval_id = fresh UUID
operation_id = exact plan UUID
action = apply | rollback
plan_sha256 = SHA256(canonical plan JSON)
capsule_sha256 = reviewed four-file runtime digest
binding_sha256 = SHA256(canonical plan.binding JSON)
from, to = exact reviewed names
not_before, expires_at = bounded Unix timestamps
journal_sha256 = null for apply; SHA256(canonical current journal) for rollback
```

Review includes the exact plan hash, which also binds source/prepared/configuration/system-policy fingerprints and initial hostname. Supply the descriptor's **file-byte SHA-256**, distinct from canonical-plan hashing. `--approval-file` opens a protected canonical path with `O_NOFOLLOW`; the descriptor must be read-only, root-owned mode 0400 and single-link. The coordinator revalidates the open descriptor and scope under locks. Writable, altered, expired, wrong-target, wrong-machine, stale or consumed authority cannot authorize a fresh transition.

## Apply, resume and recovery

```text
python3 -I -B RELEASE/runtime/cli.py apply \
  --plan PLAN --approval-file GRANT --approval-sha256 GRANT_FILE_SHA256
python3 -I -B RELEASE/runtime/cli.py status --plan PLAN
python3 -I -B RELEASE/runtime/cli.py reconcile \
  --plan PLAN --approval-file GRANT --approval-sha256 GRANT_FILE_SHA256
```

The root coordinator obtains its own lock, then the existing administrative and transport locks without waiting indefinitely. It persists the original plan, reserves the grant and establishes the legacy maintenance-pending barrier. It creates a unique read-only successor receipt, applies hostname persistence and effective naming, then updates the candidate/active prepared authorization facets and configuration reference. Every replacement uses file and parent-directory fsync. Journal events record each durable phase; process interruption between a replacement and its phase update is handled idempotently.

The successor changes only `approval_id` and `target_hostname`. The original receipt remains intact. Transport generation, Compose, generated files, service identities, mail data and running containers are preserved. Completion requires consistency plus the **unchanged legacy SDK's preflight**, executed as the deployment owner with the matching maintenance ID. Only then is the barrier released and the grant consumed. The original host guard is never ignored or disabled.

A failed/interrupted operation remains fenced. Reconcile only the same approved operation with the same non-expired authority; unknown mixed bytes, foreign barriers, changed sources/system policy or divergent bindings are refused. A completed reconcile is read-only/idempotent. A repeated `apply` is refused as consumed.

If forward approval expires, do not edit it or the ledger. Obtain a fresh rollback grant bound to the exact current journal. An interrupted rollback can similarly be reauthorized with a fresh rollback grant bound to its current journal; superseded grants are retained/consumed. Recover to the original state before planning another forward operation. Never manufacture a new grant merely to bypass unexpected state: investigate the divergence first.

## Host persistence

The managed drop-in sets `preserve_hostname: true`. `/etc/hosts` is preserved byte-for-byte; the operation does not edit cloud-init host templates or override their alias management. A real reboot test demonstrated that cloud user-data can override `manage_etc_hosts` from a system drop-in, so the final candidate avoids racing that provider-owned file. All existing aliases remain. Local resolution of the new effective name through the existing NSS configuration is a mandatory completion check; if unavailable, the operation stays fenced for recovery rather than adding a resolver dependency or altering DNS. Verify that prerequisite on the intended production host, whose effective name is already the requested name.

Other cloud-init modules, caches, provider metadata, networking, DNS and public SMTP identities are untouched. An existing unmanaged identity drop-in is a conflict, not an overwrite opportunity. Changes to other cloud-init configuration between planning and execution invalidate the plan.

The effective kernel name is set using the local `hostname` utility and immediately re-read. Merely requesting a transient name with `hostnamectl` can leave a valid static name dominant; the VM test discovered this and the candidate verifies the actual result. Static/effective name and persistence require actual reboot qualification. No production reboot is authorized by the isolated qualification.

## Rollback

Create a fresh independent `rollback` grant bound to the current plan and exact journal, then:

```text
python3 -I -B RELEASE/runtime/cli.py rollback \
  --plan PLAN --approval-file ROLLBACK_GRANT --approval-sha256 GRANT_FILE_SHA256
```

Full rollback restores the original scoped files, their owner/group/mode/xattrs and the initial effective hostname. It verifies those attributes/bytes before releasing the barrier. Successor receipts, grants and journals remain as protected audit evidence. It does not restore messages, alter queues or restart services. Rollback never overwrites unknown changed configuration or a subsequently changed public registry; investigate/replan rather than forcing it.

If the initial effective hostname was already the new name, restoring old authorization deliberately restores the host-guard refusal. That is a safe recovery state, not nominal maintenance. The isolated suite separately tests full system rollback and the already-renamed starting case. A compatible **code rollback** can simply remove the one-shot launcher while retaining the accepted v1 successor: the unchanged legacy reader remains sufficient.

## Backup error patch

`tooling/mail07cr-patch-backup.py` is an output producer, not an installer. It accepts only the known original wrapper digest or its exact patched digest, and produces the reviewed result without running any backup. The patch changes only bounded error reporting; the success branch remains byte-identical. Unknown/malformed/oversized child output is replaced with a fixed safe code; raw stdout/stderr, secrets and command arguments are not logged. Installation requires separate production approval.

## Ox-OS reuse and licensing

The engine/adapter boundary, plan/grant/journal contracts and tests can inform Ox-OS. Current code is in Infra Layer under its existing AGPL-3.0-only license; included legacy fixtures are from the same repository. No Ox-OS code or third-party implementation was imported, redistributed or migrated here. Before any cross-repository reuse, establish destination licensing/redistribution compatibility and qualify the relevant adapter. The proposal does not authorize a global platform migration, provider lifecycle delegation or changing the scope of `VERIFIED_BACKUP_REQUIRED`: this operation snapshots only its own authorization/system configuration metadata.
