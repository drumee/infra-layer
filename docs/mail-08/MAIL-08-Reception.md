# MAIL-08 — Exact candidate submitted for reception

Verdict: `MAIL_08_MULTIDOMAIN_SMTP_CANDIDATE_QUALIFIED`.

| Item | Exact reference |
|---|---|
| Qualification/build source | `68aff9b0e893091ec9a5c36d5247f66e0035b154` |
| SDK source | `f77b1791c97727a3c8dcaa805107df60d3d98b65` |
| SDK version | `0.1.0-alpha.8-mail08.2` |
| SDK archive SHA-256 | `220057a2a7df22af217670ac95ae6c5038b0175ee3ba430dc573dce29940f8e1` |
| Producer source | `71b5b15a016f65f72376a0f5f1f70c7f0abefe93` |
| Tested producer core | `022e4903f56bf96ce6bd7cc06025f474b0526710` — all original core files unchanged |
| Retained pre-existing helper | Exact `create-mailbox` from `b87a10eedffb2e80f82175d5aed3dff6bbc95360` |
| Received capsule | `mail08-candidate-68aff9b0e893.tar.gz`, 407745 bytes |
| Capsule SHA-256 | `23b81dca80a68ca9bd153ed741d8b44b67d171094f8e63fb8304795da8af273a` |

The capsule contains the complete 58-member SDK archive, scoped producer source,
unchanged received byte transport and its rollback runtime, documentation and
expurgated qualification evidence. It excludes the standalone provider prototype,
private keys, SMTP secrets, databases, messages, live configuration and approval grants.
The shared renderer schema is included. Two builds give identical bytes.

A fresh isolated extraction acquires/verifies all 58 SDK members and passes six
profile tests plus six unchanged helper tests. See [exact reception receipt](evidence/candidate-reception.json),
[delivery inventory](evidence/delivery.json) and [integrated report](MAIL-08-Qualification.md).
Earlier packaging archive `d60a41ba5a398b426a6e26d3f040c44995a7fb4849cb3e604eb8934b192d574e`
is retained only as a failed packaging attempt; it is not the received candidate.

Draft stacked PRs:

- [Infra Layer #53](https://github.com/drumee/infra-layer/pull/53), based on `feat/ka-blog-01ir`.
- [Debian producer #21](https://github.com/drumee/debian/pull/21), based on `feature/mail-07-internal-relay`.

Both use `feat/mail-08-multidomain`. PR #50/#52 remain draft and unmerged. The
reference producer branch's existing helper was preserved through source integration;
no PR was merged and no package was published.

Authoritative artifact host/root:

`testbox:/home/somanos/artifacts/infra-layer/MAIL-08/candidate-20261230-01/`

The capsule/receipt are in `inputs/`; private logs and expurgated proofs in `evidence/`;
custodian-controlled encrypted captures, retained old/new ext4 images and recovery
inputs remain protected in `work/`/the owned VM. Required keys/configurations are
also encrypted and their off-VM decryption verified. The run is completed, pinned,
qualification-required and backup-required; content manifests explicitly exclude
live protected work without making it eligible for deletion. The prior MAIL-08A run
retains its original identity. No VM reboot occurred.

Use the canonical `tooling/artifacts.py` / `tooling/artifacts-cleanup`, never a custom
age-based deletion job. Cleanup previews by default; only explicitly eligible,
completed, expired, unpinned runs without qualification/backup holds can be removed
with `--apply`. Do not unpin or remove these proofs before reception and a separate
retention decision. The current lab's owned services/tunnel/containers are stopped;
twenty pre-existing neighbors retain exact IDs/images/start times.

Production is unchanged. No Internet email was sent. Public DNS/SPF/DMARC/inbox
proof, confirmed reply reception, actual deployed Ghost/MySQL image reception and
production timer results remain separate rollout gates. The laboratory's MySQL
8.0.44 Debian workaround is not authorization to replace production MySQL 8.4.
Follow [the production runbook](MAIL-08-Production-Runbook.md) only after exact-candidate
reception and a new explicit production authorization. No administrative approval
has been issued by the builder or receiver.
