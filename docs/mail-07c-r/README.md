# MAIL-07C-R — Diagnosis and approval dossier

Status: **`MAIL_07C_R_DIAGNOSIS_COMPLETE`**, validated by the owner. Original remediation rejected; revised controlled migration retaining `oxymot-fr` awaits validation. No production remediation.

- [Diagnosis, MAIL-07C comparison and source/deployment distinctions](MAIL-07C-R-Diagnosis.md)
- [Revised native host-identity migration and rollback, requiring owner approval](MAIL-07C-R-Remediation-Plan.md)
- [Qualification matrix and remaining R6 evidence](MAIL-07C-R-Qualification.md)
- [Effective dependency graph and lock order](dependencies.md)
- [OX-LC-01 task-requirement conformity matrix and reference limitation](ox-lc-01-conformity.md)

Only redacted receipts are stored in `evidence/`. Canonical raw evidence remains pinned on oxymot.fr under `/root/artifacts/infra-layer/MAIL-07C-R/diagnosis-20261228/`; its artifact-tool source and checksums are retained there. The run is resumable for the explicit R4 approval gate. Do not execute the remediation commands merely because this dossier has been committed or a PR opened.

- [Mechanism, authorization and transaction design](host-identity-migration-design.md)
- [Migration test plan and isolated error-patch results](hostname-migration-test-plan.md)
- [Review-only proposals](proposals/README.md)
