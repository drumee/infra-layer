# MAIL-08 — Migration and recovery qualification

Scope: synthetic data in the isolated native MAIL VM only. No production SQLite
file was opened, edited, copied or reset. The original source-authority identity is
preserved throughout migration. Qualification does not grant production installation.

## Administrative transition

The existing unversioned schema (`PRAGMA user_version=0`) moves explicitly to 2.
The same registry inode, owner marker, descriptor lock, meta/operations tables,
request identifiers and revisions remain authoritative. The migration adds the
sender-domain catalog and migration journal in one `BEGIN IMMEDIATE` transaction.
Preimage, result, desired/applied state and schema version commit together.

The native synthetic baseline contains eleven stable mailbox UUIDs, two receiving
domains, aliases and three legacy sending accounts. Old SMTP deliveries from both
receiving domains and real IMAPS reads pass before the upgrade. The receiving
mailboxes/aliases remain identical after normalization of the existing implicit
`credential_generation=1` default. No mailbox or receiving domain is created for
somanos.com. The in-place 0 -> 2 transition preserves the SQLite inode.

Version-2 domain records contain public identity/selector/key references, never
private key bytes or portable-state dependencies on an arbitrary source pathname.
Private source files are separately protected transport inputs. A native cold
catalog phase precedes the existing hot administrative projection. It uses the
same SQLite operation ID, not an independent configuration authority.

## Automated boundary tests

The producer's migration tests cover transaction rollback around DDL/state/commit,
real process interruption, exact replay, request collision/altered intent, unknown
schema versions, authorization refusal, pending operations, incompatible down,
and retained retired domain/key reservations across down/up. Model/storage tests
cover exact grants, typed quotas, receiving-domain separation, private state,
relational coherence, descriptor locking and stable ownership. Six sender-catalog
unit scenarios interrupt prepare, stop, native commit, config commit, receipt
commit and completion; replay is idempotent and cannot clear another operation's
maintenance barrier.

Integrated qualification also kills the actual catalog child after native commit
but before configuration commit. Status refuses the incoherent gap without changing
its files. Explicit reconciliation completes the same operation. Exact replay
returns its original result; altered intent is refused. Two non-no-op concurrent
requests with the same base revision produce one winner and one stale-revision
refusal (bounded lock contention may first return busy and is retried explicitly).
A first concurrency fixture accidentally included a no-op; its failure is retained
and is not evidence against the CAS contract.

## SDK acquisition and compatibility

The SDK is delivered as a complete unpublished archive with 58 closed members and
an exact derived receipt. The previous receipt/reader are retained. The producer's
six profile tests pass for exact schema/capabilities, altered/extra/symlink members,
corrupt archive refusal and preservation, profile dispatch and missing-state refusal.
The corruption fixture now creates a safe-mode extra member to test the intended
membership error; a group-writable file correctly failed the stronger unsafe-file
check first. Guards were not relaxed.

A native integration failure demonstrated that the old domain maintenance path
refused even a released recovery fence. SDK `.2` uses the existing exact
phase/device/inode predicate consistently: active, restoring or divergent fences
remain denied. The old SDK/receipt are not edited. A separate interrupted receipt
cleanup defect is fixed in the producer: replay clears only its own barrier,
syncs the directory and preserves a foreign maintenance barrier.

## Real historical recovery

The frozen legacy reader/source/58-member SDK snapshot captures a real cold
checkpoint on dedicated ext4 storage. The laboratory custodian's private decryption
key remains on testbox; only its public key enters the VM. The checkpoint is
encrypted, copied outside the VM and its decrypted payload digest checked. The
verified off-server copy is restored using the exact historical reader onto a
distinct ext4 device. Native re-sealing/release succeeds, the authority is coherent
at schema 0 and actual historic messages are read over IMAPS. The original current
source image/data are retained. This is actual restoration, not an archive listing.

The harness initially allowed the kernel to recycle a loop device, and the source/
target alias guard correctly refused it. Retaining cold source/previous target
mounts prevents device identity reuse. No inode/UUID/fence is manually reapproved.

After the historical target had been released, returning to the preserved original
source left that completed target journal in the parent directory. A subsequent
source-resume correctly refused the incompatible journal. No journal was cleared:
the new encrypted capture remains fenced, is verified off-server, and is consumed
by the explicit replacement-restore protocol, which archives prior completed
journals through its existing native logic. A normal backup/source-resume must then
be verified on the restored current target. These stages are reported separately;
a failed source-resume is never relabeled a successful backup cycle.

## Completed recovery and rollback gates

Schema-2 real restoration, consumed daily-quota preservation, normal post-restore
backup/source-resume, functional schema down/up and preservation of old/new messages
all pass. See `MAIL-08-Qualification.md` and its exact delivery/reception receipts.
These are isolated observations; production approval and reception remain separate.
