# Qualification — component results and integration hold

Lab: testbox's owned `mail07cr-identity-vm`, no public port binding, cloud identity
`mail07cr-isolated-20261228`, 1536 MiB / 2 vCPU. No production data/key/recipient
is used. A namespace/veth underlay stands for two hosts; real kernel WireGuard
and nftables run across it. Native Postfix/Dovecot/policy/OpenDKIM fixture images
are pinned. The Ghost transport fixture uses **the actual installed Nodemailer
10.6.7**, not a full Ghost app/UI. The real Ghost parser was probed read-only for
types and `_FILE` resolution.

## Evidence

| Suite | Result | Scope |
|---|---|---|
| Node unit suite | 450/450 pass | Existing authorization/storage/TLS controls; new sender, quota and managed-boundary tests |
| Pure VPN policy | 12/12 pass | Strict flow, /32s, UID/port/backend, no NAT/transit; no-flow ordered rules equal original |
| protocol.json | PASS_PROTOCOL | Real end-to-end TLS/AUTH, password/auth/name/CA/From refusals, controlled MX receipt, native Somanos/Oxymot DKIM verification, quota/restart/queue drain |
| isolation.json | PASS_ISOLATION | Real kernel negative flow/UID tests, Unix peer credentials, fail-closed outage, restarts, original-runtime rollback/reapply and neighbor preservation |
| provider-life.json | PASS_PROVIDER_LIFECYCLE | Standalone cold runtime/domain enrollment, config preimage/mode, native account/quota and independent revocation |
| provider-rollback.json | PASS_PROVIDER_ROLLBACK | Actual revoked AUTH refusal, old account works, standalone legacy policy/transport/config restored |
| ghost-tls-absence.stdout | PASS | Exact Nodemailer requires STARTTLS and does not AUTH when unavailable |
| managed-compatibility.json | INTEGRATION_BLOCK_CONFIRMED | Frozen 58-file verifier rejects overlay; administrative projection loses quotas/refuses foreign sender; prototype rejects managed target |

No full VPS reboot or integrated encrypted backup/copy/selective restore with the
new producer contract is proven. Earlier MAIL evidence remains valid for the
**unchanged production version**, not for this incomplete integration.

## Original T01–T30 matrix

`LAB PASS` means only the named isolated component. `OBSERVED` concerns unchanged
production, not an installed candidate. `PENDING` is not a successful test.

| ID | Control | Result and proof / limit |
|---|---|---|
| T01 | Oxymot website | OBSERVED anonymous public availability; no deployment |
| T02 | Somanos website | OBSERVED anonymous public availability; no deployment |
| T03 | Existing SMTP preservation | OBSERVED audit/TLS; identities/config unchanged |
| T04 | Private connectivity | Existing VPN qualified; LAB PASS full new SMTP flow |
| T05 | No new public exposure | LAB PASS binds/policy; no production listener added |
| T06 | Internal SMTP name | Numeric loopback/private routing; explicit TLS peer name, no public DNS fallback |
| T07 | Valid authentication | LAB PASS exact Ghost-shipped transport/native SASL |
| T08 | Invalid authentication | LAB PASS actual bad password refused |
| T09 | Anonymous relay | LAB PASS submission without AUTH refused |
| T10 | TLS required | LAB PASS requireTLS fails before AUTH if STARTTLS unavailable |
| T11 | Certificate validation | LAB PASS wrong name/untrusted issuer; existing units also cover expiry/chain |
| T12 | Unauthorized senders | LAB PASS unauthorized envelope and From rejected |
| T13 | Somanos DKIM | LAB PASS synthetic somanos.test; real somanos.com key/DNS PENDING |
| T14 | Oxymot DKIM preservation | LAB PASS old identity/native signature verification |
| T15 | SPF | Proposal only; real external authentication PENDING |
| T16 | DMARC | Authoritative reread needed; actual recipient headers PENDING |
| T17 | Domain alignment | LAB PASS From/envelope/DKIM; external Authentication-Results PENDING |
| T18 | Rate limits | LAB PASS minute/restart; unit rolling-day/generation/account isolation |
| T19 | Transaction from Ghost | Transport LAB PASS and controlled recipient receipt; actual Ghost app PENDING |
| T20 | Ghost password reset | PENDING authorized actual application workflow |
| T21 | Gmail | PENDING one authorized address recorded privately; zero real sends |
| T22 | Outlook | PENDING authorized inbox and received-message proof |
| T23 | Yahoo | PENDING authorized inbox and received-message proof |
| T24 | Zoho | PENDING authorized inbox and received-message proof |
| T25 | Logs/trace | LAB PASS bounded logs/private message-ID proof; producer journal integration BLOCKED |
| T26 | Errors/queue | LAB PASS refusal/recovery/queue drain; managed administration/monitoring BLOCKED |
| T27 | Persistence | LAB PASS policy/connector restart; full reboot untested; managed contract BLOCKED |
| T28 | Neighbors | LAB PASS old VM neighbors; unchanged production audited; no Matomo endpoint identified |
| T29 | Credential revocation | LAB PASS actual AUTH refusal independent of old account; producer transaction BLOCKED |
| T30 | Rollback | LAB PASS network/standalone provider; managed code/journal/backup rollback BLOCKED |

For each real recipient, later record relay acceptance, remote MX acceptance,
actual receipt, inbox/spam/quarantine, SPF/DKIM/DMARC headers, UTC time and delay
separately. Redact recipient/reset token/content in public evidence. Relay 250
and lab DKIM validation do not prove external inbox receipt.

## Additional connector/tunnel controls

Kernel tests reject root/non-designated UID SMTP, other private ports
22/25/587/3306, reverse initiation, another Docker backend port and public SMTP
egress. Unix root is rejected by peer credentials. Server UID reaches only its
exact private static backend:587. Tunnel outage fails closed and recovers. No
default route, forwarding setting, VPN key or old VM container image/start identity
changes. Accepted original VPN files are unchanged in Git.

IPv6 is not a tunnel address family; the inet-family UID catch-all/forward fence
has no IPv6 application exception. Pure policy review covers this absence; no
dedicated live IPv6 application bypass attempt was recorded. Do not claim it.

## Lifecycle conformity

Use the [earlier task-level OX-LC-01 mapping](../mail-07c-r/ox-lc-01-conformity.md),
not an invented independently numbered original specification. Connector units
and Ghost Compose have no provider lifecycle hook, backup/restore call, shared
recovery scope or provider readiness dependency for independent application work.
Own restarts preserve provider neighbors. Native cold enrollment is explicitly
owner-operated, never a Ghost dependency. Managed maintenance/backup conformity
cannot yet be claimed: it is the reason for the hold, not a reason to bypass
`VERIFIED_BACKUP_REQUIRED` or the administrative authority.
