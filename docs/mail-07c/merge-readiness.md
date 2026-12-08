# Merge preparation — no merge authorization

Both reviewed heads are non-draft, conflict-free against their **current parents**,
with successful CI. This is not a claim that either PR already targets main.

| Repository | PR / reviewed baseline | Current base | Checks |
| --- | --- | --- | --- |
| Infra Layer | #45, fba95618e0e6409a7ce1967cd8e98f42349fd422, plus closure-only child | feat/mail-06-private | 6/6 including SonarCloud |
| Debian | #20, b59220b9bac5e2f0ea6e465c05b64c7446087f59 | feat/mail-06-private | 4/4 |

## Dependency and integration order

Debian's mail consumer lock explicitly pins Infra Layer payload f2d6f5dc, package
0.1.0-alpha.7-mail07c.5, SHA256 a1252edb95a984c97c2f6e40937aadd1e27eb964e58b30f639b686ba39f140fe.
It is a local unpublished archive, not a floating branch or registry fallback. Keep
that exact archive accessible with the source lock after integration. The later
closure/operations documentation does not replace the package payload reference.

1. Resolve the existing parent stacks under their own authorizations before claiming
   main integration. Open Infra Layer chain is #36 → #38 → #39 → #40 → #41 → #42 → #45;
   current Debian mail chain is #13 → #15 → #16 → #17 → #18 → #19 → #20. Debian #13's
   current target is feat/container-distribution; this closure does not certify that
   distribution branch's independent integration state.
2. Recommended order for the two requested PRs: **Infra Layer #45 first, Debian #20
   second**, after their respective parent dependencies are integrated or as explicit
   stack consolidation into those parents. Merging #45/#20 into their current bases
   alone does not integrate the stacks into main.
3. Prefer history-preserving merges for this pinned stack. Preserve the deployed
   source/archive references; do not squash/rebase/retarget blindly or regenerate a
   production candidate merely because a merge SHA changes. After an authorized
   base change, recheck conflicts and applicable CI against the new base.

Parent stacks were identified, not re-audited or merged in this task. There is no
new feature or general qualification campaign. No merge is performed without explicit
owner authorization. Full production Thunderbird acceptance is confirmed by the owner on 2026-12-08;
accepted delivery incidents do not hold development closure open.

## Production deployment isolation

Infra Layer's checked-in workflow is Quality: test, contracts, lint, dependency audit
and packaging, with no production SSH/deployment step. Debian CI validates the tree;
its Release workflow is triggered by version tags or explicit workflow_dispatch,
not an ordinary branch merge. Release can publish packages/images/site artifacts;
no release tag, registry publish or dispatch is authorized by this closure.

The active mail unit invokes the installed `/opt/infra-mail-pilot/debian` operator,
not a Git checkout or floating branch. Source is hash-locked and package acquisition
requires explicit local archive verification. The existing website pull timers are
not mail-upgrade mechanisms. No change to a repository base, merge or CI success is
an authorization to replace the installed SDK, run the mail upgrade CLI, rebuild an
image or change a source lock. Future mail updates require an explicit operator
maintenance action, exact manifest and preserved rollback/backups.

## Targeted review disposition

- Exact installed Debian regular files and package lock hashes match retained archives.
- Original data roots/credential identities, private relay boundaries and abuse limits
  remain preserved; no identified new regression in bounded production evidence.
- No production password, private key or correspondence belongs in the committed
  dossier; only public settings, source and aggregated results are included.
- The version remains the existing prerelease; no stable release is invented.
- Existing release/backup/rollback instructions remain applicable. Source/operations
  provenance is separate from the installed payload and from future merge commits.
- Deferred forwarding and unperformed application cutovers remain explicit.

Evidence: close-installed-integrity.json, close-runtime-observations.json,
close-pr-review.json and final CI receipts in the pinned MAIL-07C run.
