# Reviewed sources and historical proof

GitHub read-only PR audit on 2026-12-05:

- [Infra Layer MAIL-05 #40](https://github.com/drumee/infra-layer/pull/40),
  head `626fa8d2538236e622da6a3f7519fa80e6a0e40e`, draft.
- [Infra Layer artifact policy #41](https://github.com/drumee/infra-layer/pull/41),
  head `e636fb1382a8ca44782a0cb7e1341c04d87c5229`, draft.
- [Infra Layer MAIL-06 #42](https://github.com/drumee/infra-layer/pull/42),
  head `003031fdb073bc57e65f4034251569e2fe7abe9a`, draft.
- [Debian MAIL-05 #17](https://github.com/drumee/debian/pull/17),
  head `c68aad40e769efe6e8646f387826ad847e52d615`, draft.
- [Debian MAIL-06 #19](https://github.com/drumee/debian/pull/19),
  head `3e503964a29f485e4e3c1ddbd240a184555adf1d`, draft.
- [MAIL-05 consumer qualification #122](https://github.com/somanos/oxymot/pull/122),
  head `86b30ed84bdc1b5e78641804aa0dce182c62ef86`, draft; cold ext4 checkpoint/replacement storage acceptance.
- [MAIL-06 dossier #124](https://github.com/somanos/oxymot/pull/124),
  head `3d76b5dac81d09c6dd778952fe0ad1a4758f0b73`, draft; private/public boundaries and Docker26/29 evidence.
- [MAIL-04 integration #121](https://github.com/somanos/oxymot/pull/121),
  head `db47ccf6f55473e82d90173c69ff1df6ca19822e`, draft; real Ghost transactions and synthetic future SMTP interface, not a live business workflow.
- Later local Infra MAIL-07: `9866ab8`, `ee593d0`, `aeeb8a0`, with evidence on
  testbox under `/home/somanos/artifacts/oxymot/mail-07/internal-relay-20261124/`.
  Application observations and interrupted route/upgrade receipts were inspected.
  The route campaign remains failed and is not reused as a successful rollback test.

MAIL-06 retained originals remain on testbox under
`/home/somanos/artifacts/oxymot/mail-06/commissioning-20261115/` and
`/home/somanos/artifacts/oxymot/mail-06/private-docker29-20261115/`.
MAIL-05's frozen producer/archive identities and native checkpoint receipts are
in the existing `docs/mail-05/README.md` and the paired consumer dossier. Their
qualification applies only to those exact software/filesystem/restore boundaries.
No merge or production rollout is implied by these draft PRs.
