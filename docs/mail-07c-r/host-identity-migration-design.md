# Proposed native host-identity migration contract

> Historical R4 checkpoint/design below, preserved for traceability. The owner subsequently approved isolated development and qualification. The delivered candidate is now qualified **only in isolation**; see [the exact candidate reception](MAIL-07C-R-Host-Identity-Migration-Qualification.md) and [current operating contract](host-identity-operations.md). No production installation is authorized. The final candidate preserves `/etc/hosts` and validates existing NSS resolution, instead of adding an alias that cloud user-data could overwrite.

## Historical pre-implementation record

**Design only. No migration API, launcher or production authorization has been implemented or deployed by this revision.** The current installed guard is intentionally still refusing the unamended authorization. This document makes the new capability reviewable before engineering/production approval.

## Existing authorization and exact checks

Installed producer: `/opt/infra-mail-pilot/debian/profiles/mail/`.

1. `professional-activation.cjs:read` reads `cfg.professional_activation={file,sha256}`. It rejects unsafe/noncanonical references, wrong reference fields/hash, acceptance/private-mode mixtures, symlinks, non-regular or multi-link files, unauthorized ownership, any writable receipt mode and oversized files. It accepts a receipt owned by root or the deployment owner; the observed receipt is owner UID 1000, mode 0400.
2. The installed consumer verifies all package members against `infra-source-lock.json` before loading the SDK. It rejects modified or extra members. An in-place library patch followed by recalculated local hashes is not an acquisition or qualification procedure.
3. `capabilities/mail-service/professional.js:plan` checks the nine-field `drumee.mail-professional-activation/1` receipt, its contract/environment/UUID, machine-ID shape, normalized transport digest, Docker-version shape, numeric root identity and required security features.
4. `prepared` requires the context receipt to equal the receipt embedded in prepared state, forbids acceptance/private-mode mixing, calls `host`, and validates the current TLS projection, name, dates and trust chain.
5. `host` requires the exact OS hostname, machine ID and Docker version. It then verifies writable ext4, canonical root, ownership and device/inode. The first combined failure reports `MAIL_PROFESSIONAL_HOST_MISMATCH`; it does not identify which member differed.
6. `verifyPrepared` compares the active object with the candidate's stored prepared object, Compose and sealed file inventory/digests. Runtime verification separately binds containers, images, transport revision and storage. Passing only the host check is insufficient.

The receipt has no asymmetric signature, signing-key ID or signature verifier in this installed contract. SHA-256 pinning is an integrity reference, not an asymmetric signature. Protected metadata must nevertheless be treated as authorization, not editable configuration. This proposal preserves the existing trust model and adds explicit independent approval for the transition; it does not introduce a new signing service or cryptographic protocol.

## New operation and authority

Proposed operations: read-only `plan`, guarded `apply`, same-request `reconcile`, and explicit `rollback` for **OS host identity only**. They are distinct from public SMTP `identity set`.

An operation requires all of:

- caller is the exact current deployment owner; normal local administrator remains trusted;
- explicit execution authorization and a unique request ID;
- exact current transport revision, configuration hash, original receipt hash and prepared-state hashes;
- a separately reviewed, root-owned, read-only, regular single-link approval descriptor, bound to this deployment and this exact staged capsule digest;
- old authorized name `vps-c5f4cd75`, new intended name `oxymot-fr`, and observed current runtime name equal to the intended new name;
- unchanged original machine ID, Docker version, canonical root/owner/device/inode, environment and transport digest;
- current provider-instance/DMI corroboration and root-filesystem UUID fingerprints matching those explicitly approved from the continuity plan;
- no conflicting maintenance/recovery transition or altered source/input while locks are acquired.

The root-approved descriptor must not be self-created or approved by the migration routine. A root launcher may open a mode-0400 descriptor and pass a read-only inherited FD to the deployment-owner process after dropping privileges. The consumer must validate descriptor ownership/mode/link count/open mode, its exact schema/hash/scope, request ID, expiry and expected inputs. An environment boolean, observed machine ID, caller-supplied JSON string or `authorized:true` alone is not sufficient. Root must never execute mutable service-owned code while retaining root privileges; the launcher is independently pinned, and service code runs only after privilege drop.

This is not remote attestation against a hostile root administrator or a fully cloned OS. Such a stronger guarantee would require another trust architecture and is not claimed. A foreign host with a different stable binding is rejected even if it uses the desired hostname.

## Successor receipt and strictly bounded changes

Create a fresh v1 receipt containing only two changes: a new `approval_id` and `target_hostname=oxymot-fr`. Preserve every other field exactly. Root authority links its old and new hashes in a transition descriptor. Do not overwrite or delete the original receipt.

The native operation, not a human editor, manages a recoverable change to:

1. a new read-only successor receipt at a unique operation-specific path;
2. the professional-authorization facet of `candidates/<active-transport-revision>/prepared.json`;
3. the same facet of `durable/operator-state/prepared.json`;
4. only `professional_activation.file` and `.sha256` in the private configuration;
5. a scoped operation journal and recognized maintenance-pending marker outside the candidate.

The host-binding transition is orthogonal to the transport generation. The transport revision, Compose, generated files and digests, public service hostname, keys, private projections, registry generation, mailbox identities, storage identities and running container labels remain unchanged. The old prepared metadata bytes are retained in the verified operation recovery snapshot. Historical candidates are not broadly rewritten.

This explicitly extends the producer's allowed metadata transition contract, following the discipline of existing native rebinding; it does not reuse the offline replacement-storage API or its authorizations. Whether all legacy consistency checks permit this host-only rebind must be demonstrated in the isolated test. Any incompatibility blocks installation rather than licensing arbitrary resealing.

## Transaction and failure recovery

Use the existing administrative descriptor lock and native transport lock, in their established order and bounded acquisition semantics. No recursive acquisition of the same lock, service activation, Compose, backup or restore is allowed in the migration transaction.

Suggested durable phases, to be implemented and fault-tested:

| Phase | Durable fact / required recovery |
|---|---|
| `planned` | Exact immutable inputs and new identity, no live writes |
| `approved` | Independent root approval, verified metadata recovery snapshot and fresh continuity checks |
| `staged` | Journal, old bytes and successor receipt persisted; supported maintenance fenced by the recognized pending marker |
| `committing` | Managed metadata replacements with file/directory fsync; interrupted mixed state is not accepted |
| `verified` | All copies/ref hashes agree; unchanged guard validates the new receipt; legacy runtime/transport checks pass |
| `authorization-applied` | Journal records authorization success; ordinary maintenance barrier released only under validated consistency |
| `hostname-persistence-applied` | Root launcher records the separately approved static/cloud-init/local-alias changes |
| `completed` | Both authorization and host-persistence results are explicit; no global deployment lifecycle |

Reconciliation must use the same request ID, immutable approval and expected old/new hashes. It must not mint another approval, choose a different target, accept unknown mixed files or erase an unresolved barrier. Test every partial-write boundary. A consistent approved successor state is distinct from an unauthorized mismatch; no fallback to arbitrary names or automatic admission is allowed.

After authorization commits, call the unchanged legacy v5 read-only preflight with the matching maintenance ID and successor receipt. This is a key compatibility gate: the old installed source lock and all 58 SDK members must still verify byte-for-byte. The existing backup, lifecycle and TLS callers then consume a properly amended v1 authorization; they do not depend on a permanently patched guard or an overlay that only some callers understand.

The staged capsule is not installed over `.cache/consumer`, and the ordinary global `mail upgrade runtime` path is not a bootstrap shortcut. The capsule must be acquired from its own reviewed fixed manifest/archive and never from a floating registry install. Its packaging and distribution launcher are pending implementation; no nonexistent release digest is supplied.

## Host persistence and local naming

Current effective cloud-init state is `preserve_hostname=false`, version 25.1.4. Cached metadata still supplies the provider hostname. `/etc/hosts` currently has an old-name entry at 127.0.1.1. The source of the deliberate transient change is not inferred from those caches.

After approval, root host configuration is a separate recorded phase: static name `oxymot-fr`, runtime name retained, local `preserve_hostname: true` drop-in, and only the necessary local alias addition preserving unrelated/compatibility entries. Do not clear cloud-init caches, disable cloud-init globally, run `cloud-init clean`, change instance IDs, renew network leases forcibly, modify provider PTR or change SMTP `mail.oxymot.fr`.

If interrupted after authorization but before persistence, current runtime maintenance can be authorized while reboot persistence is still incomplete. Record that state and reconcile it; do not declare full success. Reboot validation first belongs in a dedicated isolated VM with the observed cloud metadata. No production reboot or network restart is included in this design approval.

## Rollback semantics

Distinguish two outcomes:

- **Preferred compatible-code rollback:** remove the one-shot candidate or optional error patch while preserving the valid new v1 receipt and verified metadata. It must remain usable by the unchanged legacy v5 guard. This retains `oxymot-fr` and nominal maintenance.
- **Authorization rollback:** restore exact prior authorization metadata through the journal under explicit authority, while keeping the owner's chosen OS hostname. The old host mismatch returns by design; maintenance is safely refused. This is a recovery state, not nominal success. Do not rename the host automatically to conceal this consequence.

Keep both receipts, operation journals and valid new backups. Never restore mailboxes, delete queues, restart SMTP roles or invoke a consumer application rollback to roll back this operation.
