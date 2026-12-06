# MAIL-07B — pilot activation dossier

**Owner authorization received on 2026-12-06. Activation is blocked by capacity.**
The owner approved the consolidated pilot request associated with dossier commit
`4dd7f8d25ae365cca8212380847cb39d0b959b75`; reference UUID
`b9a13c64-98aa-47e4-b75c-1c3ddca57604`. Approval persists for that exact scope;
no second activation approval is required after its prerequisites are met.

Current status: **MAIL_07B_BLOCKED** (`TARGET_RAM_BELOW_APPROVED_MINIMUM`). A new
read-only admission check found4012281856 bytes RAM (3.74GiB), below the approved
minimum8589934592 bytes (8GiB). The owner must arrange the provider capacity change
and its cost/restart window. The approved dossier does not authorize an automatic
provider resize or reboot. No public install, port opening, DNS/PTR change or
Internet test message has occurred. Provider TCP25 status, effective PTR, IP
reputation, public TLS, real receipt, off-host backup and Thunderbird acceptance
remain unverified. Resume the already authorized installation after capacity is
confirmed; preserve the software candidate and all prior qualification evidence.

| Area | Actual state at blocked admission |
| --- | --- |
| Public SMTP reception | Not installed; no25 listener; pilot MX not published |
| Direct SMTP emission | Planned direct-MX; outbound25/provider status not tested |
| SMTP Submission |465/587 rendered and target Compose syntax accepted; not started |
| IMAPS |993 rendered; no public account or listener created |
| Public exposure security | Existing host/Docker rules read; additive pilot rules staged; external tests pending |
| Gmail deliverability | Controlled recipient supplied privately; zero messages sent |
| Yahoo deliverability | Controlled independent recipient supplied privately; zero messages sent |
| Outlook/Hotmail deliverability | No controlled recipient supplied; not tested |
| Thunderbird | Configuration and ten-step owner recipe prepared; no GUI acceptance claimed |
| Operations/rollback | Existing qualified mechanisms retained; target-specific procedures staged; no public rollback claim |

## Candidate and scope

- Core: `61446b0b3e833281752e93309bd138e2d4d7ac16`, including payload commit
  `b09322f9712a8d94c35d0883c42d2ef3fe3a3f7f`.
- Debian: `7f3a980f66b3592b9ecd7e8f1afa7334c8e49a58`.
- Package: `0.1.0-alpha.7-mail07ar.1`, SHA256
  `31907437f7ee312ad395e601154499d7e89ceb3704d509820d23ab421c2d1b0f`.
- [Infra Layer PR45](https://github.com/drumee/infra-layer/pull/45) and
  [Debian PR20](https://github.com/drumee/debian/pull/20) are mutually compatible,
  unmerged and mergeable against their existing MAIL-06 feature bases. Their
  existing-base stacking is preserved; no retarget or merge is implied.
- Qualified components/images are reused. The prior Docker29 runtime evidence,
  packaging,439 unit/24 contract/31 security/24 Debian tests and9 hosted checks
  are retained, not replayed as a new laboratory campaign.

Target is confirmed by the owner: `debian@oxymot.fr`, host `vps-c5f4cd75`,
public IPv4 `15.235.100.230`. The selected pilot is deliberately isolated:
`mail-pilot.oxymot.fr`, mailbox `test@pilot.oxymot.fr`. Existing wildcard DNS
currently synthesizes both IPv4 and IPv6 answers. A new explicit owner with only
A avoids publishing unqualified IPv6 mail and leaves `mail.oxymot.fr` alone.
Existing root MX remain OVH; no existing mailbox, SMTP provider or application
relay is switched. The installed form relay still uses `mail.drumee.com:587`.

## Prepared deliverables

- [Preparation proofs and retained checks](evidence.md).
- [Candidate manifest](candidate-manifest.json) and protected complete bundle.
- [Read-only target audit and compatibility delta](target-audit.md).
- [Network, DNS, provider and capacity gates](network-dns.md).
- [Exact proposed zone records](pilot.zone.proposed), [firewall](firewall.proposed.nft)
  and [ACME-only vhost](nginx-acme.proposed.conf).
- [Installation/TLS procedure](installation.md), [operations](operations.md),
  [rollback](rollback.md), [Internet matrix](internet-qualification.md).
- [Thunderbird settings and owner acceptance](thunderbird.md).
- [One consolidated authorization request](activation-request.md).

Authoritative new evidence and the protected deployable bundle are on testbox:
`/home/somanos/artifacts/infra-layer/MAIL-07B/pilot-preparation-20261205/`.
Local preparation has the same path on asohka. The MAIL-07AR directory is unchanged.
Private keys, verifiers, passwords, recipient addresses and raw operational output
are excluded from Git. No public install, DNS/PTR change, message, provider removal,
existing-account migration or PR merge has occurred.
