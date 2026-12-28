# MAIL-07C-R5A — Independent administrative reception

**Historical R5A review request; independently approved and executed during R5B on 28 December 2026.** The owner confirmed the actual descriptor path and SHA-256 `eab86be698af3e25a960eda441f67d676136860f92d0d582810824d85d574f87`. The assistant did not issue that grant. It was validated and consumed by the exact qualified capsule. See [current production reception](MAIL-07C-R-Production-Qualification.md); the request below is retained for traceability and must not be used to mint or reuse an approval.

## Exact production plan

| Item | Value |
|---|---|
| Operation UUID | `1f936944-59bf-45c1-b54d-d1a54dd22c1a` |
| Authorized transition | `vps-c5f4cd75` → `oxymot-fr` |
| Initial effective name | `oxymot-fr` |
| Canonical plan SHA-256 — grant field | `5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5` |
| Plan file SHA-256 — sha256sum | `4a1a91d0f200fb4d9293d3e1bb19196a21c5f5d583cf79570543637ae46da823` |
| Binding SHA-256 — grant field | `3e09287068516e00a96576eba2c2bed7c56a0270492f9868804bfd908108b359` |
| Capsule SHA-256 | `e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083` |
| Accepted archive SHA-256 | `71d98b6f4e2e40270bf006668317e9f9377eeb14cd1d17b79c70d9daebefadc9` |
| Profile file SHA-256 | `406c6dcbfaf71228b637f45dfda15c943bc5dad41c6977d41bf1af622f1ba5f7` |
| Scoped rollback preimage SHA-256 | `ac58f7392e92452def3879c4e02417d5752537808100597ddc4ea24ac7d96c43` |
| Private review bundle SHA-256 | `d3237c215a3dccc73aa97fd1d350633b6df0f9d14787b6df5e946a23aff9175b` |

The canonical JSON digest differs from the file-byte digest because the saved file includes its serialization/newline. Use **the canonical plan hash** in `plan_sha256`; use the eventual grant's **file-byte hash** for the execution command.

Private authoritative locations on the VPS:

```text
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/production-plan.json
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/work/production-profile.json
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/inputs/administrative-review.tar.gz
```

Verified private off-host copy:

```text
testbox:/home/somanos/artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01/inputs/administrative-review.tar.gz
```

The bundle includes the full sensitive plan, profile snapshot, input/rollback fingerprints, verified scoped preimage and preservation receipts. It contains no migration grant. Both hosts retain protected canonical artifact runs; do not publish their private contents in Git or chat.

## Administrative review and independent issuance

The administrator must review the full private plan and its stable-machine corroboration, old/proposed authorization facets, exact source/configuration/prepared hashes, system-policy fingerprints and recovery material. Identifiers/hashes are corroboration, not cryptographic machine attestation. Recheck freshness before issuance; changed live inputs require investigation and a new reviewed plan, not force/resealing.

Only an independent administrator may create the grant. The assistant has not created a grant or executable grant template on the VPS. The following **non-executable schema illustration** deliberately leaves identity/time values unset:

```json
{
  "contract": "drumee.host-identity-approval/1",
  "approval_id": "<fresh UUID chosen by the independent administrator>",
  "action": "apply",
  "operation_id": "1f936944-59bf-45c1-b54d-d1a54dd22c1a",
  "plan_sha256": "5bb798e1396432815b81cbd13126e4850a18422419b6bd6cc7817523a56f91b5",
  "capsule_sha256": "e64257fc37fd7765a6207171a78d73ee8ca66c8af6d5f7ccfb16ca6cfff7a083",
  "binding_sha256": "3e09287068516e00a96576eba2c2bed7c56a0270492f9868804bfd908108b359",
  "from": "vps-c5f4cd75",
  "to": "oxymot-fr",
  "not_before": "<administrator-selected Unix timestamp, integer>",
  "expires_at": "<administrator-selected bounded Unix expiry, integer>",
  "journal_sha256": null
}
```

The actual descriptor must be a canonical-path regular single-link file, root-owned, mode **0400**, with no symlink traversal. Suggested private location:

```text
/root/artifacts/infra-layer/MAIL-07C-R/production-preparation-20261228-01/work/administrative-approval.json
```

Choose a short execution window; never reuse an old/consumed grant. Supply the descriptor's absolute path and SHA-256 after independent approval. Do not copy the illustration's placeholder strings into a purported usable grant. A chat acknowledgement alone must not cause the assistant to auto-mint the protected descriptor.

## Execution boundary

The accepted code is staged at:

```text
/opt/infra-host-identity/releases/a387b41e478a-e64257fc37fd
```

Its bytes match the accepted archive and capsule. `/var/lib/drumee-host-identity` is root-owned 0700, empty, on verified writable persistent ext4; an owned write/fsync/readback probe succeeded. No migration journal or consumption entry exists yet.

After independent plan approval and receipt of the actual descriptor/hash, revalidate all live preconditions and invoke only the qualified capsule. The wrapper patch is already produced privately with the accepted output hash, but is not installed. No provider container restart, VPS reboot, global update, merge/npm publication, VPN or Ghost work is included.

The next phase must separately observe new production ciphertext, integrity, existing off-host copy, actual isolated selective restoration and successful **real scheduled** backup/monitor jobs. A manual success or the earlier isolated qualification cannot close R6. Any production reboot requires distinct explicit authorization.
