# MAIL-07C-R — Host identity migration candidate reception

Historical isolated reception. The owner subsequently approved production preparation and the independently approved plan was applied; see [current production reception](MAIL-07C-R-Production-Qualification.md). The results below retain their original isolated scope.

**Verdict: `MAIL_07C_R_HOST_IDENTITY_MIGRATION_QUALIFIED`.** Qualification is limited to the isolated candidate. Nothing was installed or changed on production during this phase. A new explicit production authorization is required; this is not a production R6 PASS.

## Exact deliverable and state distinctions

| State | Evidence |
|---|---|
| Implemented in source | `a387b41e478a0f193d8ca8393c55c93f47719a5d`; runtime introduced in `3381a16b92ad00259abc137e4126e64dd958a0e7` and byte-identical in the delivered commit |
| Qualified in isolation | Dedicated owned KVM guest on testbox, synthetic data, frozen legacy SDK/producer, real native services/backup/restore/systemd/reboots |
| Packaged | Deterministic local allowlisted archive; exact packaged backup patch producer executed successfully |
| Published as platform/npm package | **No**; no registry fallback, global upgrade or package publication |
| Installed in production | **No** |
| Verified in production | **No**; separate authorization and production reception remain necessary |

- Capsule SHA-256: `e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083`.
- Archive SHA-256: `71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9`.
- Archive: `evidence/host-identity-a387b41e478a-a.tar.gz` in the private run below.
- Original SDK: `f2d6f5dc2536f8a9c5079a64f4322d948443adf3`, `0.1.0-alpha.7-mail07c.5`.
- Original distribution: `b59220b9bac5e2f0ea6e465c05b64c7446087f59`.
- All **58** installed SDK members still matched their frozen inventory at closeout; no guard/cache/source-lock was patched.

The laboratory SDK archive was reconstructed from Git and checked member-for-member against the frozen lock. Its tarball hash differs from the historical npm archive; exact member bytes, not a falsely claimed identical archive container, establish the baseline.

## Architecture and authorization

A root coordinator manages a protected plan, independent grant, consumption ledger and recoverable journal. A fixed `mail-professional-v1` adapter changes the authorization facet of existing v1 metadata; the unchanged legacy reader performs admission. There is no Oxymot hostname/domain branch in the runtime and no application lifecycle delegation.

The transition distinguishes machine continuity, system hostname, public network/SMTP identity and maintenance authorization. Machine ID, hostname, DMI and filesystem fingerprints are corroboration, not independent cryptographic attestation. Root authority is reviewed separately and bound to the exact machine/plan/code/input fingerprints and old/new identities. The trust boundary excludes hostile root, a full OS clone and deliberate destruction of protected administrative state. No signature is claimed for the existing receipt or the protected local grant; no signed registry is edited.

Only a new receipt UUID and authorized hostname change in the v1 receipt. Both prepared authorization facets and the configuration reference are updated under the existing native locks and maintenance barrier. The original receipt, original bytes/attributes and operation history remain available. No SMTP backup/restore, service restart/recreation, image replacement or consumer operation is initiated by migration.

The final candidate preserves `/etc/hosts` exactly, verifies local resolution using the existing NSS configuration, changes static/effective hostname and adds only `preserve_hostname: true` in its owned drop-in. A real reboot exposed user-data precedence over `manage_etc_hosts`; the candidate therefore avoids racing that provider-owned alias file. Other cloud-init configuration changes invalidate the reviewed plan. Actual production user-data must still be reviewed before approval.

Full rollback restores scoped original bytes, ownership, modes, xattrs and initial effective name. If that initial name was already the new name, restoring old authorization deliberately restores native refusal. A compatible code rollback can retain the valid new v1 receipt and persistent name: native maintenance is independent of the capsule.

## Bench and evidence custody

Execution host and authoritative private run:

```text
testbox
/home/somanos/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/
```

Owned VM: `mail07cr-identity-vm`, guest initial/new names `mail-identity-qualification` / `mail-renamed-qualification`. A further migration to `mail-alternate-qualification` and rollback demonstrated reuse beyond one name pair. No production host was a test target.

The VM used a fresh overlay over a copied immutable base, not a clone of the live historical guest disk. Historical MAIL-07C artifacts and the old qualification VM were preserved. Its outer network was disconnected after bootstrap; it had no public port binding. Native SMTP/filtering, DNS/MX fixtures and clients ran only inside the isolated bench. No external email, Ghost connection, somanos.com change, WireGuard installation, DNS/MX/PTR change or paid service was introduced.

Canonical artifact implementation: unchanged `tooling/artifacts.py`, SHA-256 `9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`. Raw evidence, credentials, ciphertext, private plans/grants and recovery data remain private; only expurgated receipts enter Git. The run stays pinned with qualification/backup protections. Cleanup is the canonical preview-first `artifacts-cleanup`, never a broad deletion job.

Final reboot gates exported and hash-verified the journal, profile, plans, system files and guest evidence onto testbox **before** reboot. The final package/recovery evidence is also mirrored there. An earlier gate omitted the external journal directory and an early polling attempt timed out; those harness failures remain recorded, were corrected and are not the qualification proof for the final candidate.

## Qualification results

**20 transaction/security test methods passed**, including systematic SIGKILL/reconcile at **23 forward and 17 rollback boundaries**, plus targeted expiry, contention and divergent-state cases. **10 bounded error-propagation tests passed**. Real integration additionally covered a reboot while hostname and authorization metadata differed, complete rollback/reboot, already-renamed admission, scheduled jobs and ciphertext restoration.

| ID | Isolated result | Evidence / scope |
|---|---|---|
| H01 | PASS | Unchanged legacy v5 accepts original receipt/name |
| H02 | PASS | Actual deliberate drift returns `MAIL_PROFESSIONAL_HOST_MISMATCH`; no guard bypass |
| H03 | PASS | Legacy preflight, backup and maintenance accept the successor |
| H04 | PASS | Real binding reader rejects foreign machine ID in private mount/UTS namespace with the same hostname; parent machine unchanged |
| H05 | PASS | Root/device/inode/Docker/ownership/source divergence and unsafe locks refused; actual writable ext4 binding survives reboot |
| H06 | PASS | Each stable anchor and system-policy drift refused; missing/changed observed anchors do not silently become matches |
| H07 | PASS | Altered configuration/prepared/source or wrong grant scope refused before transition |
| H08 | PASS | Wrong-owner/writable/write-capable/multi-link/unsafe authority and symlink path refused |
| H09 | PASS | Altered, expired, wrong-request and consumed authority refused; expired interrupted recovery needs a fresh journal-bound rollback grant |
| H10 | PASS | No force/ignore-host/acceptance/grant-minting production option; root-independent review is an external requirement |
| H11 | PASS | Successor differs only in hostname/approval UUID; original receipt preserved |
| H12 | PASS | All 58 frozen members remain exact; no installed guard/cache resealing |
| H13 | PASS | Public service/registry/secrets/transport fingerprints unchanged during identity windows; separate synthetic TLS renewal occurred afterwards |
| H14 | PASS | Container IDs/StartedAt/images and storage/queue snapshots unchanged inside migration windows |
| H15 | PASS | 23 forward interruption boundaries and real critical-gap reboot recover; inconsistent maintenance is refused |
| H16 | PASS | Actual competing process and native lock contention refused without deadlock; second stale plan refused |
| H17 | PASS | Foreign barrier, stale journal authority and unknown changed files remain refused |
| H18 | PASS | Frozen native backup, TLS maintenance and restoration work after successor admission |
| H19 | PASS | Static/effective generic target names agree; no hardcoded production name in runtime |
| H20 | PASS | New hostname persists across real VM reboot with old cached provider hostname |
| H21 | PASS | Existing NSS resolves the new name; user-data-managed hosts file stays unchanged; effective preservation checked |
| H22 | PASS | Actual SIGKILL between hostname and metadata, reboot with retained barrier, then same-operation reconcile |
| H23 | PASS | Actual native snapshots and full adapted encrypted export succeed with frozen data-plane stack |
| H24 | PASS | Missing/stale export and short-lived fixture certificate correctly alert; fresh export/renewal restores nominal monitoring |
| H25 | PASS | Backup and monitor timer events verified using raw D-Bus monotonic timestamps after the observation gate; both jobs succeed |
| H26 | PASS | Off-host ciphertext hash/size, decryption, all inner manifests, corrupt-snapshot rejection and actual selective restoration verified |
| H27 | PASS | No consuming application installed or needed; migration has no consumer lifecycle edge |
| H28 | PASS | Actual Docker event window contains no provider lifecycle action; identity/rollback preserve provider state |
| H29 | PASS | Frozen legacy callers alone consume the successor; no permanent capsule overlay is needed |
| H30 | PASS | Already-renamed starting case and original-authorization rollback/refusal covered in transaction tests and real native drift refusal |
| H31 | PASS | Deterministic exact package, VM byte equivalence and execution of its own packaged strict patch producer |
| H32 | PASS within scope | Production untouched; historical bench resources preserved; final bench neighbour/readiness receipt retained |

### Operational proof

The reference backup wrapper's only production-code change is bounded native error reporting. Its success branch is unchanged. Strict producer preimage/output hashes are:

```text
original  0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073
patched   0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec
```

A real adapted wrapper invocation propagated `MAIL_PROFESSIONAL_HOST_MISMATCH` after intentional isolated drift and succeeded after restoring the authorized name. Unknown/malformed/oversized/non-UTF8 child output cannot inject secrets or arbitrary codes into reports. The exact packaged producer also generated the expected output from the archived original.

The laboratory wrapper explicitly adapts paths/project, synthetic encryption recipient, network-fence verification and timer calendar. These adaptations are **not production changes**. The first monitor timer correctly warned about the fixture's two-day certificate; its evidence was preserved. The unchanged native TLS maintenance API renewed only that synthetic leaf without replacing containers. New real timer observations then showed nominal backup and monitoring. Human-formatted monotonic timestamps were replaced with raw D-Bus integers in the qualification reader.

A controlled deferred SMTP message survived identity operations and reboots, then drained after the independent fixture receiver recovered; it was received exactly once. Synthetic mailbox restoration compared folders, attachment bytes, flags and internal dates. A new four-mailbox encrypted export was copied to testbox, hash/size verified and returned to the VM. After decryption and verification of all inner files, intentional snapshot corruption was refused. Recovery from the verified ciphertext then supported real native dsync restoration and IMAPS comparison; recovered hashes, UID/GID, modes and message mtimes matched.

Failures in early VM bootstrap, staging permissions, duplicate initialization, artifact permissions, reboot polling, cloud-managed aliases, timer timestamp formatting and ciphertext handoff ownership are retained in the same private run. They were resolved in the bench/harness or final candidate as appropriate; no failed evidence was erased or reclassified as a pass. A superseded package had matching runtime bytes but lacked the standalone patch resource path; the delivered archive fixes and directly tests that path.

## Evidence index

All paths below are relative to the authoritative run on testbox.

| Proof | File |
|---|---|
| Final 20 transaction tests | `evidence/command-889e70d31a274b32892f8dd96c7a4423.log` |
| Real foreign/altered/consumed authority refusals | `evidence/command-4f01cf99264a47898502fb79a18b5079.log` |
| Critical-gap process interruption | `evidence/command-b74b81fd38f5474ab23a97bdede063d2.log` |
| Critical-gap real reboot receipt | `evidence/mirror-final-critical-gap.json` |
| Resume after reboot | `evidence/command-f6bf4e76900347529f3e655e690e2e2d.log` |
| Full rollback | `evidence/command-4d0f5c14052e4db8a0709022cf115a04.log` |
| Rollback reboot | `evidence/mirror-final-rollback.json`, `evidence/command-384c7b01c6ea42a293e2d038a835b109.log` |
| Already-renamed apply / persistence | `evidence/command-9b57bef53df7412fad220d57639ade2b.log`, `evidence/mirror-final-persistent-target.json` |
| Preserved deferred queue, exactly-once fixture delivery | `evidence/command-2665655b0fae43bbac1941882ed8b4bd.log`, `evidence/command-93c45f239214420f97dfb2d4d1217297.log` |
| Independent second name pair / Docker events | `evidence/command-5ee6b1ad994f4b4d89000e099a16d2b0.log`, guest `docker-identity-window.jsonl` in final mirror |
| Real selective restore | `evidence/command-213df571076b40c19b9dc1ec27f4bba5.log` and final ciphertext restoration below |
| Scheduled success + actual error propagation | `evidence/command-9162d767cf27479195432d8367297a42.log` |
| Off-host copy | `evidence/offhost-copy.json` |
| Ciphertext integrity/refusal/recovery/native restore | `evidence/command-2e0e296fe39f441897afd1ad1216988d.log` |
| Exact final package qualification | `evidence/package-qualification.json`, `evidence/command-e9fd0377f99b4e39b0ba886ce5e7ae9e.log` |
| Final source/health/resources | `evidence/final-health.json` |
| Final guest recovery/evidence mirror | `evidence/guest-final-qualification.tar.gz`, `evidence/mirror-final-qualification.json` |

The final VM had 2 vCPUs, 1,540,960,256 bytes guest RAM, 946,888,704 bytes available and 20,056,625,152 bytes available disk at the recorded closeout sample. Its outer limit was 2 GiB / 2 CPUs. Node was v22.23.3, Docker 29.9.2 and Python 3.13.5. Monitoring reported no critical/warning condition. These are isolated-bench observations, not production capacity measurements; the one-shot candidate introduces no resident production daemon.

## OX-LC-01 and remaining gates

The migration's recovery snapshot covers its own metadata/system settings, not application or whole-provider data. Its locks and journal are independent of Oxy-form/Ghost lifecycle. Backups, restoration and monitoring are provider-owned tests executed separately, never invoked by migration. The existing [conformity matrix](ox-lc-01-conformity.md) distinguishes accepted task invariants from broader platform work; no global Ox-OS migration or licensing transfer occurred.

Remaining production gates: new explicit authorization; fresh real-machine/source/lock/state-storage/NSS/effective cloud-policy review; independently reviewed production grant; scoped verified preimage; actual production apply/reception; real scheduled backup/monitor/off-host-copy results and isolated restoration of the new production backup. A production reboot, if required, needs its own approved window. No production PASS is inferred from this candidate verdict.

See the [operating contract](host-identity-operations.md) and [production/rollback runbook](host-identity-production-runbook.md). All normal and full recovery paths retain the original authorization and reject attempts to reuse stale/consumed administrative approval. AGPL-3.0-only source/contract reuse can be evaluated for Ox-OS only after destination licensing and qualification review; no unestablished redistribution or platform transfer is performed here.
