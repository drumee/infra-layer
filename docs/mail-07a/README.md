# MAIL-07A professional mail qualification

Historical report. The corrective [MAIL-07A-R delivery](../mail-07ar/README.md)
provides the current differential verdict and evidence; this original record is
preserved without upgrading its historical observations.

**MAIL_07A_PROFESSIONAL_MAIL_BLOCKED** — the implemented SMTP/IMAP subset passes;
the complete requested professional-mail contract is not qualified. This is a
partial engineering delivery, not a declaration that all missing features were
implemented. No production, public DNS or Internet SMTP operation occurred.

The audit reuses MAIL-05/06 and the later local MAIL-07 branch rather than
replacing the mail stack. The base is `aeeb8a0` (MAIL-07), descending from
Infra Layer MAIL-06 `003031f`. MAIL-07's interrupted route campaign is **not**
promoted to successful evidence. All previous resources remain in place.

| Area | Verdict | Scope / remaining issue |
| --- | --- | --- |
| Internal SMTP relay | Qualified with reservations | Existing authenticated, source-filtered private listener; fresh authenticated private submission and refusal of an unallocated source; application adapters remain historically scoped |
| Interserver SMTP | Qualified with reservations | Fresh controlled reception, local-recipient validation, no relay, STARTTLS and direct-MX transport; inbound filtering incomplete |
| SMTP Submission | Qualified | Fresh 465/587 TLS/AUTH, envelope/header grants, native DKIM, credential revocation; synthetic peers only |
| IMAPS | Qualified | Fresh 993, mailbox/domain isolation, folders, flags, copy/delete, simultaneous sessions and password rotation |
| Multiple domains | Qualified with reservations | Two prepared domains, two boxes each, distinct keys/selectors verified; live domain add/delete is missing |
| Account management | Qualified with reservations | Existing SQLite administrator and generation-bound projection; fresh rotation; no full administrative CLI replay |
| Persistence / backup | Qualified with reservations | Fresh native spool restart and retained mailbox after credential changes; MAIL-05 cold replacement-storage proof is historical, not a fresh mailbox-only restore |
| Security | Blocked | Incoming SPF/DKIM/DMARC verification and spam filtering are not implemented; rate isolation/persistence verified; full brute-force campaign remains incomplete |
| Application integration | Qualified with reservations | Generic client freshly exercised; MAIL-04/07 application evidence historical and scoped, not freshly replayed against this archive |
| Production preparation | Prepared with reservations | Review-only exposure profile and runbook; public activation remains unsupported by the private-target contract |

## Changes and checks

- Add `@drumee/infra-layer/mail-service/exposure`: pure review-only network
  projection, configurable host ports, forbidden-port/collision checks, source
  restrictions and Docker forwarding review requirements. It executes nothing.
- Add retained native qualification using the existing harness and unchanged
  packaged Postfix/Dovecot/OpenDKIM/policy runtime. Four synthetic boxes span
  `oxymot.fr` and `other.invalid` on **internal** `10.244.57.0/24`; no host ports.
- Add supplemental protocol observations to the existing native campaign,
  including second-domain signing and IMAP folder/session operations.
- Correct development-only `minimatch` to 11.0.10 and `cross-spawn` to 7.1.1,
  including the required glob-helper resolution. No production dependency added.
- Unit suite: **433 passed**. Lint: **0 errors, 0 new findings** (23 existing
  warnings). Dependency audit: **0 vulnerabilities**. Packed consumer check passes.
- Native final report: **64 successful observations**, plus **8 targeted security observations**, `PASS_IMPLEMENTED_SUBSET`,
  unchanged frozen fixture sources during execution. This status is deliberately
  narrower than MAIL-07A's final verdict.

## Evidence and retained failures

Authoritative testbox run:
`/home/somanos/artifacts/infra-layer/MAIL-07A/qualification-20261205/`.
Local checks are retained on `asohka` at the same path. The native archive SHA256
is `e9927bac2be71ec634147a91b91b41ad39211a92ae66f873dd1ece18afe3b399`.
Native report SHA256 is recorded in [native-summary.json](native-summary.json).
The canonical retention tool is pinned at
`9e61a80ad688eae98b712fb7f8685feb78e96597b9da4135b36d259026a75f76`.
The work trees contain synthetic secrets/messages and remain private and backup
protected; they are excluded from evidence checksums deliberately. The report,
commands, fixture adaptations and executed qualifier are independently checksummed.

An initial preparation lacked the consumer receipt and stopped before containers.
The next fixture passed transport checks but omitted the added mailbox verifiers
from rotation input. Its failure is retained, and corrected fixture `final` passes.
The first local unit attempt used shared installed dependencies and an inventory
without the new module. A locked clean install and explicit inventory entry
resolve those failures. No test exclusion, quality threshold or runtime guard
was weakened. Only MAIL-07A containers were stopped; no legacy container was
removed. Native data, spool and candidate directories remain retained.

See [differential.md](differential.md), [qualification.md](qualification.md),
[administration.md](administration.md), [clients.md](clients.md),
[production.md](production.md) and [references.md](references.md).

## Targeted security completion

[security-summary.json](security-summary.json) records invalid IMAP password refusal,
the pre-restart message read after recreating the service containers, authenticated
private1587, refusal of source10.244.57.200 outside the explicit allocation,
per-account rate refusal with another account unaffected, persisted refusal after
policy restart and absence of current fixture passwords/private-key markers from
all four service logs. This checks current synthetic secrets, not all historical
Git or every possible secret format. The original running container IDs remain
present. MAIL-07A services are stopped; data and named resources are retained.
