# MAIL-07C-R4 — Revised host-identity migration plan

> Historical R4 checkpoint/design below, preserved for traceability. The owner subsequently approved isolated development and qualification. The delivered candidate is now qualified **only in isolation**; see [the exact candidate reception](MAIL-07C-R-Host-Identity-Migration-Qualification.md) and [current operating contract](host-identity-operations.md). No production installation is authorized. The final candidate preserves `/etc/hosts` and validates existing NSS resolution, instead of adding an alias that cloud user-data could overwrite.

## Historical pre-implementation record

**Revision 2, 28 December 2026. Awaiting validation; no production modification applied.** The owner validated the diagnosis and rejected restoring the old OS hostname. The intended hostname is **`oxymot-fr`**. The previous transient-name rollback proposal is superseded and must not be executed.

## 1. Decision and implementation status

There is no qualified host-name migration operation in the installed MAIL-07C implementation. This plan therefore proposes a small, explicit Infra Layer capability and a pinned one-shot maintenance capsule, followed by isolated qualification. It does **not** represent an available migration command or a qualified production fix.

The existing host guard remains enabled and unchanged. The migration will create a successor authorization under an independently approved transaction, rather than tolerate a hostname mismatch. It must not hand-edit protected files, remove the hostname comparison, accept any hostname matching a machine ID, rewrite source-lock hashes to accept a modified SDK, or change the SMTP public identity.

Approval requested at this stage concerns this revised design and development/qualification of an isolated candidate. Before any production migration, the exact capsule, file manifest, archive/source digests, test results and rollback evidence must be frozen and submitted for explicit R5 authorization. A design approval alone is not permission to install an unimplemented security transition.

## 2. Mechanism producing the refusal

See [the mechanism and migration design](host-identity-migration-design.md) for precise file paths and validations. The call chain is:

```text
backup wrapper → operator.js → admin/maintenance.py [administrative lock]
 → admin/maintenance.cjs → operateMailService(preflight)
 → Professional.prepared → Professional.host
 → MAIL_PROFESSIONAL_HOST_MISMATCH
```

The v1 authorization is protected JSON, **not an asymmetric cryptographic signature**: nine exact fields, a read-only regular single-link file, authorized ownership, a SHA-256 reference in private configuration, and an identical professional receipt embedded in prepared state. Prepared/candidate consistency, transport/storage/runtime identities and source inventory are checked separately. No signature field or signing-key protocol exists in this installed receipt contract. If a separate signed authority is discovered, stop and require its issuer's supported migration instead of regenerating a signature locally.

## 3. Existing operations examined and rejected for this use

| Existing mechanism | Actual scope | Why it is not host-name migration |
|---|---|---|
| `mail identity set`, `planMailIdentityChange` | Public SMTP service hostname, transport specification and cold service transition | Would affect EHLO/service identity; forbidden here |
| `rebindMailServiceStorage` | Explicit offline checkpoint onto replacement storage | Requires cold recovery/fencing and replacement device; not the same VPS rename |
| `mail upgrade runtime` | Guarded mail runtime transition | Runs the old host-bound preflight first and has a cold service lifecycle; not a rename contract |
| `prepareMailService` with a different receipt | Preparation and sealed-candidate checks | Does not migrate existing authorization/config/prepared pointers coherently |
| Receipt/JSON/source-cache editing | No supported migration semantics | Rejected: would bypass provenance, consistency and recovery safeguards |

## 4. Continuity of the legitimate VPS

Current read-only evidence is in `evidence/continuity.json`. The original approval digest, machine ID, Docker version, service-root device and inode match. The root is writable ext4. These original bindings must all remain unchanged during migration.

Additional corroboration: cached cloud instance ID and DMI product UUID match each other; their hashes and the root filesystem UUID hash are retained without publishing the raw identifiers. Those additional IDs were not fields of the 8 December receipt and must not be presented as retrospectively attested historical values. They become explicit anchors of the new root-approved transition after independent administrator review.

Local identifiers can be cloned or changed by a privileged attacker; they are not remote attestation. The trust boundary continues to include the legitimate local administrator. A matching hostname or machine ID alone never authorizes a migration. A different machine ID, disk/root identity, instance/DMI identity, owner, deployment, transport digest, current receipt or prepared generation must fail closed.

## 5. Proposed minimal native capability

Introduce an explicit host-identity-only plan/apply/reconcile/rollback contract in Infra Layer and a narrow distribution launcher. Proposed API names and files are design identifiers, not implemented commands:

- `capabilities/mail-service/host-identity.js`: strict plan validation and journalled metadata migration;
- mail-service exports/types: expose only the explicit transition and recovery operations;
- isolated maintenance launcher: uses the existing administrative lock and distinct transport lock; executes as the existing deployment owner;
- a separately staged, hash-pinned capsule: uses the new capability without modifying the installed v5 consumer cache or its source lock.

The capsule must work with the frozen v5 receipt/prepared contracts and demonstrate that **the unchanged installed v5 guard accepts the successor authorization**. `professional.js` need not lose or relax any check. No running image, Compose file, source mount, SMTP role or application is upgraded or recreated.

Only two fields change in the successor v1 receipt: `target_hostname=oxymot-fr` and a new `approval_id`. Machine ID, Docker version, environment, transport digest, root device and root inode remain identical. The old receipt remains intact. A separate transition journal links the old and new receipt hashes and records the explicit administrator authority.

The native transaction may update only the authorization facet of the active candidate's prepared metadata, its operator-state copy and the configuration reference to the new read-only receipt. This is a new, deliberately qualified metadata-rebinding operation, analogous in discipline to existing native recovery rebinding, **not permission to edit seals manually**. Transport revision, Compose, generated configurations, private projections, registry generation, identities, public hostname and storage remain unchanged. Historical candidates are not rewritten in bulk.

## 6. Mandatory transaction and recovery contract

The complete protocol, approval descriptor and negative cases are in [host-identity-migration-design.md](host-identity-migration-design.md). Minimum sequence:

1. Produce a read-only plan from the expected original receipt/prepared/config hashes and observed stable identity. Root independently approves the exact old→new transition, deployment and capsule digest; no automatic self-approval from observed identifiers.
2. Verify a private metadata-only recovery snapshot and its hashes. Do not require a fresh mailbox backup through the currently refused path as a circular precondition. Historical encrypted backups remain intact.
3. Acquire existing bounded administrative and transport locks in the established order. Reject any outstanding maintenance, recovery or identity transition.
4. Revalidate source hashes, authority descriptor, stable identifiers and every original field except the explicitly authorized hostname. Validate the successor through the **unchanged** professional host guard against the current `oxymot-fr` host.
5. Persist a scoped pending marker/journal and immutable original metadata snapshots. Create the successor receipt, then atomically replace the managed metadata references in a recoverable sequence. No generated SMTP file, Compose operation, mailbox or queue operation is permitted.
6. Verify all metadata consistency, unchanged runtime identities and legacy v5 read-only preflight with the matching maintenance ID. Only then complete the journal and release the pending marker.
7. On interruption, reconcile using the same operation ID and approved expected digests. Never silently accept mixed old/new state, remove a barrier to pass checks, or regenerate identity seals without authority.

Any legacy compatibility or failure-closed gap found in qualification blocks production. It is not permission to modify the live cache or fall back to a general runtime upgrade.

## 7. Hostname persistence, after authorization only

Observed: static name and `/etc/hostname` still contain `vps-c5f4cd75`; transient name is `oxymot-fr`. Cloud-init **25.1.4** reports effective `merged_cfg.preserve_hostname=false`; its hostname modules are enabled and its cached provider hostname remains the old name. Therefore persistence of the desired new name has not been demonstrated.

After an approved migration candidate is ready, the host-configuration portion of R5 would:

- set the static name to `oxymot-fr`, preserving/verifying the already-correct transient name;
- add a narrowly scoped local cloud-init drop-in with `preserve_hostname: true`, leaving all other cloud-init modules and provider/instance identity untouched;
- update only the existing `127.0.1.1` local host-name alias if required for local resolution/sudo, retaining unrelated entries and not mapping `mail.oxymot.fr` to a new address;
- validate effective merged cloud-init settings and ordinary DHCP renewal behaviour without restarting production networking.

A candidate drop-in path is `/etc/cloud/cloud.cfg.d/99-mail-hostname.cfg`; it is not installed. No provider account setting, DNS, PTR, EHLO, public SMTP FQDN or certificate changes. `/etc/hosts` is local host resolution, not a public DNS zone modification; any edit must be shown as an exact scoped diff in the final execution manifest.

The ordering of host-file and authorization commits must be qualified: preserve the correct runtime `oxymot-fr` name, record each step and abort before an unexpected name change. No production reboot is authorized by this plan. Reboot/cloud-init and DHCP reassertion cases must first run in an isolated VM using the observed metadata/configuration. Actual production reboot validation, if required later, needs its own approved maintenance window; do not claim it has occurred.

References: [cloud-init hostname behaviour](https://docs.cloud-init.io/en/latest/reference/yaml_examples/update_hostname.html), [systemd hostname semantics](https://www.freedesktop.org/software/systemd/man/latest/hostnamectl.html). Test the installed versions; these references do not substitute for target evidence.

## 8. Native error propagation proposal

`proposals/backup-native-error.diff` is an **unapplied**, failure-path-only proposal against the exact archived wrapper. It recovers a known, allowlisted native error code from bounded JSON stdout and reports the code and exit status. It never logs raw stdout, stderr, full arguments, mailbox addresses or unknown strings. Non-native failures retain a generic safe code. Successful output is unchanged.

Ten isolated tests on testbox pass for the parser and wrapper failure/success paths, including synthetic secret redaction, malformed/oversized/non-UTF8 input and rejection of unknown error strings. This does not qualify the full production backup or the proposed identity migration. The existing production wrapper remains unchanged.

## 9. Qualification and acceptance gates

See [hostname-migration-test-plan.md](hostname-migration-test-plan.md). Required positive and negative tests include legitimate renamed-host admission, foreign-host refusal, root authority enforcement, provenance, source/seal preservation, interruption/replay/rollback, concurrent supported maintenance, no shared-service lifecycle calls, actual backups/monitoring, timer-triggered results, encrypted off-host copy and real isolated restoration.

An accepted plan is not a PASS. Distinguish design, implemented source, isolated qualification, packaged capsule, authorized installation and verified production. No package version, publication or source digest for an unbuilt migration capability is invented.

## 10. Files and services within the future execution scope

| Item | Proposed bounded change |
|---|---|
| New maintenance capsule outside active cache | Pinned reviewed code and manifest; no dependency or global package upgrade |
| Root-approved operation descriptor | Exact deployment, old/new identity, stable anchors, source hashes and expiry; not created in production now |
| New successor receipt + transition journal | New immutable authorization and recoverable transaction metadata |
| Active prepared metadata and config reference | Host authorization facet only, through the new native transaction |
| `/etc/hostname` and hostname state | Harmonize to `oxymot-fr` |
| Local cloud-init drop-in | Preserve deliberate hostname only |
| `/etc/hosts` | Only a reviewed local machine-alias adjustment if needed |
| Backup wrapper | Optional reviewed error-code patch after its qualification |
| SMTP daemon units, timers and containers | **No restart, recreation, schedule/dependency change or image replacement** |

Exact package/file hashes, descriptor paths and before/after metadata hashes must be frozen after implementation and testing, before requesting production installation authorization. No wildcard path replacement or registry rewrite is allowed.

## 11. Rollback without abandoning the desired hostname

Rollback must be journalled and scoped. It can remove the staged capsule/error patch and restore prior metadata or cloud-init/local-host configuration from the verified snapshot without touching messages, queues, identities or images. Keep `oxymot-fr` unless the owner explicitly decides otherwise; never automatically restore the rejected OS name.

Important limitation: reverting the authorization to the old receipt while keeping `oxymot-fr` deliberately restores the old maintenance refusal. It is a safe fail-closed rollback, **not nominal recovery**. Prefer a qualified rollback of auxiliary code with the valid new v1 receipt preserved, if legacy v5 compatibility has been proven. Record which rollback mode is used; retain both receipts, journals and valid new backups. No false promise of simultaneous old authorization and new-host admission.

If a partial metadata commit cannot be reconciled or reverted safely, retain the maintenance barrier and evidence while the already-running SMTP data plane stays untouched. Do not stop or restore SMTP to resolve an application operation.

## 12. OX-LC-01 and approval boundary

This is provider-owned identity maintenance. It does not involve Oxy-form, Ghost or somanos.com, and creates no account, key or network. Its pre-change verification covers only the metadata being changed; the transaction invokes no application backup/restore and no shared-service restart. Full mailbox backups happen afterwards as independent SMTP qualification, not as consumer lifecycle prerequisites.

The revised remediation remains **pending owner validation**. No production metadata, hostname, cloud-init setting, wrapper or authorization has been modified. The old proposed hostname restoration is rejected, not a fallback.
