# KA-BLOG-01IR — Prototype and integration hold

**HOLD: no production candidate is qualified.** The standalone transport passes,
but the frozen MAIL producer's SDK acquisition and administrative authority are
not integrated. Do not deploy this prototype. The provider CLI explicitly refuses
a managed target with `MANAGED_PROVIDER_ADAPTER_REQUIRED`.

This delivery covers read-only production audit and isolated qualification only.
No production account, key, flow grant, SMTP override or DNS change was installed.

- [Reception report and remaining gates](KA-BLOG-01IR-SMTP-Relay-Qualification.md)
- [Architecture and flow matrix](Architecture.md)
- [Audit](Audit.md)
- [Security](Security.md)
- [T01–T30 qualification matrix](Qualification.md)
- [Production runbook](Production-Runbook.md)
- [Operations and rollback](Operations-Rollback.md)

The immutable prototype reference and archive hashes are recorded in `delivery.json`
in the subsequent qualification commit. That receipt, rather than a moving branch
name, identifies the development handoff. This is not a request to approve
installation. A complete integrated candidate needs further isolated qualification,
then separate explicit reception and deployment authorization.

Private evidence is pinned on **testbox** at
`/home/somanos/artifacts/infra-layer/KA-BLOG-01IR/candidate-20261230-01/`.
Public receipts contain no passwords, password verifiers, private keys, messages
or personal test-recipient address. The owner has authorized one Gmail test
inbox privately; other providers remain unassigned.
