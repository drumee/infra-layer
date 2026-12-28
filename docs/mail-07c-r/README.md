# MAIL-07C-R — Diagnosis and approval dossier

Current production phase: [R5B applied and R6 reception](MAIL-07C-R-Production-Qualification.md). Independent approval was received and consumed by the accepted capsule. Native backup, off-host integrity and actual isolated restoration of the new production export pass; scheduled monitoring recovered. R6 closure remains blocked pending real scheduled backup/off-host-copy evidence. The production capsule remains unchanged.

Status: **`MAIL_07C_R_HOST_IDENTITY_MIGRATION_QUALIFIED`** in isolation. The owner accepted the revised R4 design and authorized isolated engineering/qualification only. The exact candidate, results and production/rollback procedure are now ready for reception. **No production installation or new production authorization.**

- [Exact isolated candidate reception and evidence](MAIL-07C-R-Host-Identity-Migration-Qualification.md)
- [Operating/security contract](host-identity-operations.md)
- [Production approval and rollback runbook](host-identity-production-runbook.md)

- [Diagnosis, MAIL-07C comparison and source/deployment distinctions](MAIL-07C-R-Diagnosis.md)
- [Historical approved R4 design and production approval boundary](MAIL-07C-R-Remediation-Plan.md)
- [Qualification matrix and remaining R6 evidence](MAIL-07C-R-Qualification.md)
- [Effective dependency graph and lock order](dependencies.md)
- [OX-LC-01 task-requirement conformity matrix and reference limitation](ox-lc-01-conformity.md)

Only redacted receipts are stored in `evidence/`. Canonical raw evidence remains pinned on oxymot.fr under `/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228/`; its artifact-tool source and checksums are retained there. That diagnostic run remains retained; the new isolated run and its protected evidence are on testbox at `/home/somanos/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/`. Do not execute the remediation commands merely because this dossier has been committed or a PR opened.

- [Mechanism, authorization and transaction design](host-identity-migration-design.md)
- [Migration test plan and isolated error-patch results](hostname-migration-test-plan.md)
- [Review-only proposals](proposals/README.md)
