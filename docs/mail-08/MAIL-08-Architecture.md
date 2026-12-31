# MAIL-08 — Architecture and isolation

The user expanded the initial MAIL-08A request into the complete MAIL-08 A–F lot.
Initial MAIL-08A evidence remains in its original pinned artifact identity;
integrated evidence uses the separate `MAIL-08/candidate-20261230-01` run. Nothing
is moved or renamed across live qualification roots.

## Sources and ownership

| Source | Starting reference | Responsibility |
|---|---|---|
| Infra Layer | 4a348886a2d283fbf0b590a5408298d98c0bd2ab | Native mail schema/policy/catalog planning and closed SDK artifact |
| Debian MAIL producer | b59220b9bac5e2f0ea6e465c05b64c7446087f59 | Existing administrative authority, CLI, projection, supervision and recovery |
| Blocked IR transport | e9b9fb0 source / 4a34888 handoff | Reused byte connectors and narrowly typed VPN flow; standalone provider helper remains forbidden |

Worktrees are `infra-layer-mail08a` and `debian-mail08a`, branch
`feat/mail-08-multidomain` in each repository. Pre-existing worktrees/dirty changes
are preserved. Production hosts are not modified or used as test targets.

```mermaid
flowchart LR
  O[Authenticated owner CLI] --> L[Existing single-writer service lock]
  L --> S[Existing SQLite authority and journals]
  S --> P[Existing prepare/barrier/commit/apply/release]
  S --> D[Owned domain/DKIM transport phase]
  D --> C[Same protected configuration and native SDK]
  P --> C
  C --> M[Postfix / Dovecot / policy / OpenDKIM]
  H[Read-only doctor] --> S
  H --> M
  B[Independent mail-owned backup/restore] --> S
  B --> M
```

The explicit domain/DKIM phase may stop/recreate the fixture provider through the
existing sealed native transition, never through an application dependency.
Accounts/quotas use the existing journaled hot registry projection. No application
readiness dependency, generic platform upgrade or shared recovery scope is added.

## Private Ghost consumption

The received IR design is retained: Ghost loopback SMTP -> unprivileged byte
sidecar -> credential-checked Unix socket -> host connector -> exact WireGuard
peer/port -> receiver connector -> existing private native submission endpoint.
STARTTLS terminates only at Ghost and Postfix. Proxies get no SMTP secret and
never select an arbitrary upstream. AllowedIPs remain exact /32s; no Docker
subnet, default route, NAT, forwarding or tunnel SSH grant is added.

MAIL-08 qualification combines that transport with the **integrated producer
authority**, including an actual Ghost reset transaction and native DKIM verification. The first public identity is `contact@somanos.com`, but all actual
test delivery remains on controlled isolated recipients/DNS, without Internet
mail or production credentials. TLS uses a fixture CA in the lab only; validation
and explicit peer identity remain mandatory. No production trust exception.

## Laboratory constraints

Use the existing owned `mail07cr-identity-vm` (authenticated VM identity
`mail07cr-isolated-20261228`, 1536 MiB/2 vCPU), preserving all eight prior mail
fixture containers. Previous IR fixtures are stopped and retained. Create only
MAIL-08-owned projects, storage and namespaces; do not restart/reconfigure old
VM services. Resource baseline: guest ~852 MiB available/19 GiB disk; testbox
~1262 MiB available at kickoff. Bound new workloads and record consumption.

Full authority/restore tests require dedicated disposable ext4 storage to satisfy
the existing filesystem/inode/replacement-root guards. No guard is changed to
accommodate the workstation's restricted filesystem. Initial model, migration,
storage and password unit tests pass in the native VM; local ownership-guard
refusals are retained separately as runner observations.

Source input archives, raw private logs, failures, checkpoints and public receipts
belong on testbox under
`/home/somanos/artifacts/infra-layer/MAIL-08/candidate-20261230-01/`.
Use the canonical artifact tool, SHA-256
`9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
Keep the run pinned/resumable until reception. Mirror required guest evidence
before any VM reboot; no reboot is currently planned.

## Historical readers and licences

A source-locked recovery reader must match its recorded writer/SDK contract.
Retain the original receipt/release for historical backups and qualify that
recovery path; do not weaken mismatch checks to read older data. Restoring a
version-2 authority must preserve its catalog, quotas and audit, not just mailboxes.

Infra Layer and the producer are maintained in their owning repositories; generic
changes do not authorize a global Ox-OS migration. Future redistribution requires
an explicit licensing review (including AGPL obligations and upstream mail/Ghost
components), integration decision and qualification. No third-party code or
automatic transfer is introduced by this architecture.

References: [SQLite transaction semantics](https://www.sqlite.org/lang_transaction.html),
[SQLite snapshot backup API](https://www.sqlite.org/backup.html), and the retained
KA-BLOG-01IR/OX-LC-01/MAIL-07C-R reports. The final integrated verdict is `MAIL_08_MULTIDOMAIN_SMTP_CANDIDATE_QUALIFIED`;
see `MAIL-08-Qualification.md` for evidence, limits and exact component references.
