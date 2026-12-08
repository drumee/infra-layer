# Differential qualification — MAIL-07C

No new general laboratory campaign. Retain MAIL-07A/AR/B observations where native
images, policies and storage contracts are unchanged. Qualify new identity, account,
DNS, backup export and application integration against the actual target.

| Requirement | Observation / evidence |
| --- | --- |
| Candidate | Exact source/package/consumer inventory pinned; both PR candidates pass CI |
| Runtime changes | Query/receipt fixes retained; hostname and exact-source scope guards tested; differential tests pass |
| Storage | Original root, spool and mailbox store identities retained through cold changes |
| Inventory | Owner states only contact forwarding; no historical mailbox to synchronize |
| Provisioning | Actual domain, contact mailbox and local operational aliases created through guarded CLI |
| DNS | Both forward authorities: sole new MX, explicit A, no AAAA, sole consolidated SPF, dedicated DKIM, monitoring DMARC; both reverse authorities: mail.oxymot.fr |
| TLS mail |25 STARTTLS,465,587 STARTTLS,993 chain/name pass externally;465/993 also pass using ISRG Root X1 as the only trust anchor |
| HTTPS identity | Owner warning matched old default HTTPS443 certificate exactly; dedicated SNI corrected it; owner confirms correction; site certificate unchanged |
| SMTP25 | External witness accepts contact RCPT; unknown recipient and open relay refused |
| Submission / IMAPS | Production account authenticates; self-message, attachment and single production DKIM signature observed |
| DKIM cryptography | Native OpenDKIM verifier on the SMTP edge network passes against public DNS; signer-only internal network verifier cannot retrieve external key |
| Gmail production | Direct MX250 independently observed; owner receipt in spam, SPF/DKIM/DMARC PASS |
| Drumee/Zoho production | Direct MX250 independently observed; owner receipt in spam, SPF/DKIM/DMARC PASS |
| Public inbound | Gmail reply present in production IMAPS; local trusted SPF/DKIM/DMARC PASS; only aggregate authentication results exported |
| Yahoo | Three historical controlled rejections retained; no new attempt; incident accepted as nonblocking |
| DSN | Three matching historical Yahoo DSNs observed, permanent5.7.2 and null reverse path; no retry or loop observed; unknown recipients rejected before DATA |
| Thunderbird | Owner reported production certificate warning, now corrected; full production send/receive acceptance to be recorded separately from pilot recipe |
| Backup | Final three-mailbox export sealed and copied off-host with SHA256 verification; nine-message off-host recovery passed with flags/dates/permissions |
| Backup failure | Isolated network-denial probe fails, alerts in journal, preserves backups; normal pull recovers |
| Form | PASS: real HTTPS200 → authenticated private SMTP → one IMAPS message; duplicate suppressed; invalid input400; no external relay |
| Other applications | Oxymotion/Ghost parameters prepared; no business-flow claim or cutover |
| Rollback | Previous software/config and DNS set retained; MAIL-07B controlled stop/restart retained; new private transport restart validation recorded in execution receipts |

## Corrections observed during execution

- Incomplete archive staging and an unsupported lifecycle --json flag refused
  before changing service code; final archives were rechecked before staging.
- First identity plan retained a derived registry hostname; refused before mutation.
  A corrective planner and regression test regenerate that field. Invalid hostnames
  are explicitly refused. Rejected/intermediate candidates are not the final payload.
- Mailbox creation does not implicitly grant SMTP: contact was explicitly enabled.
- A plain host proxy was rejected by the existing gateway-source defense. That
  defense was not relaxed. A dedicated client namespace now supplies the original
  reserved /32 identity, with authenticated TLS still mandatory.
- Adding a new application secret reference was refused by the legacy deployment
  transition guard. The qualified existing reference is reused; the distinct native
  SMTP account credential was rotated through its existing CLI. The unused candidate
  remains retained. No transition guard was bypassed.
- The deployment caller's restrictive umask suppressed declared public config modes
  and prevented the cross-UID legacy DKIM role from reading its config. Preparation
  with the intended public artifact mode0644 passed native DKIM/mail checks; secret
  projections remain0600 and directories0700. No sealed file was chmod-ed in place.
- The old application health probe authenticated SMTP every2s, triggering the intact
  per-account gate. The native HTTP health probe is selected instead. No auth limit,
  fail-closed behavior or abuse protection is weakened or reset.

No provider receipt is inferred from250, no Thunderbird GUI claim is inferred from
protocol scripts, and no global absence of backscatter is inferred from bounded tests.

The final backup encountered a permissions error while testing a private application path. The path check now uses the existing privileged backup boundary; permissions were not broadened. The failed run is retained, and the next local export and off-host pull succeeded.
