# Consolidated differential qualification

All 55 requested requirements are listed. `PASS_NEW` is an observation in this lot;
`PASS_RETAINED` references verified earlier evidence and states why it remains
applicable. `PARTIAL` is not a pass. External forwarding is `DEFERRED_BY_SCOPE`.
No `BLOCKED` public-security requirement is waived. Internet exposure,
deliverability and real production operations remain outside these observations.

Evidence codes resolve to protected logs and SHA256 in [evidence.md](evidence.md)
and [proof-index.json](proof-index.json). Individual successful observations in an
otherwise failed command are explicitly scoped; that command's aggregate failure
is preserved. H refers to the verified MAIL-07A native summary, not an invented
fresh test. Its mailbox/quota implementation and native images are retained.

| ID | Status | Evidence / applicability |
| --- | --- | --- |
| A01 | PASS_NEW | R: legitimate simulated remote-MTA mail accepted and read in IMAPS |
| A02 | PASS_NEW | N: unknown local recipient denied at RCPT |
| A03 | PASS_NEW | N: anonymous third-party relay refused on25 |
| A04 | PASS_NEW | P: authenticated465 message delivered to controlled MX25 and IMAPS |
| A05 | PASS_NEW | P: authenticated587 message delivered to controlled MX25 and IMAPS |
| A06 | PASS_NEW | N: unauthenticated external submission refused |
| A07 | PASS_NEW | U: repeated invalid credentials refused; ADM: old rotated password refused |
| A08 | PASS_NEW | N: AUTH unavailable before STARTTLS; plaintext465 refused |
| A09 | PASS_NEW | G: actual Ghost reset mail through private1587; generic private submission |
| A10 | PASS_NEW | N: unallocated source denied private1587, authenticated source allocation remains explicit |
| A11 | PASS_NEW | N: unauthorized envelope/From/Sender/Resent-From variants denied |
| A12 | PASS_NEW | P: controlled direct-MX transport and single-copy IMAPS delivery |
| B01 | PASS_NEW | N/TLS:993 handshake, trusted hostname/issuer and renewal probes |
| B02 | PASS_NEW | U/P/BK: valid mailbox authentications and received-message reads |
| B03 | PASS_NEW | U: invalid IMAP credentials refused |
| B04 | PASS_NEW | R/G/P: real received messages read through standard IMAP library |
| B05 | PASS_RETAINED | H: imap-create-folder/rename-folder/delete-folder; unchanged native IMAP folder implementation, BK additionally restores Archive |
| B06 | PASS_NEW | BK: Seen/Flagged restored and compared; H concurrent Seen visibility retained because native IMAP flag/session implementation is unchanged |
| B07 | PASS_RETAINED | H: imap-copy-message/expunge/moved-message-readable; native mailbox operations unchanged, new backup path uses separate disabled-target dsync |
| B08 | PASS_RETAINED | H: imap-concurrent-seen-visible; no IMAP session/concurrency implementation replacement, ADM additionally keeps unrelated simultaneous sessions usable |
| B09 | PASS_NEW | P: receiving-campaign message hashes retained through configuration recreations and TLS renewal; queue identity retained in upgrade proof |
| B10 | PASS_NEW | N: cross-mailbox path denied; BK: other mailbox bytes unchanged during selective restore; H cross-domain UUID isolation retained |
| C01 | PASS_NEW | DOM: CLI create/disable/enable/delete, same images/storage; cold maintenance explicitly recorded |
| C02 | PASS_NEW | DOM/ADM/BK: real CLI mailbox creation in newly added and existing domains; H multiple initial users/domain also retained |
| C03 | PASS_NEW | ADM/BK: account/session/password and restore operations leave other users usable and unchanged |
| C04 | PASS_NEW | DOM: disabled-domain direct and cross-domain alias receipt denied; H cross-domain-mailbox-isolation retained, unchanged native UUID boundary |
| C05 | PASS_NEW | ADM/DOM: CLI alias create/delete, active-domain RCPT acceptance, disabled target-domain alias refusal; H actual alias delivery retained because UUID alias mapping is unchanged |
| C06 | DEFERRED_BY_SCOPE | External redirection absent; local aliases remain. See forwarding.md |
| C07 | PASS_RETAINED | H: IMAP hard quota and full-quota LMTP temporary refusal/queue persistence; native quota plugin and transition protocol unchanged; ADM freshly creates explicit quota |
| C08 | PASS_NEW | ADM: CLI rotation, old password refused/new accepted, another user's password unchanged |
| C09 | PASS_NEW | ADM: active IMAP/SMTP sessions revoked on disable; other sessions survive; reactivate/logical delete and explicit separate purge verified |
| C10 | PASS_RETAINED | H: native-dkim-verifies/second-domain-distinct-dkim-verifies; OpenDKIM and key-table algorithm unchanged; DOM freshly rotates selector/key and P verifies final outgoing signatures |
| D01 | PASS_RETAINED | H: controlled MX451 retains deferred message; SMTP queue/retry implementation and controlled MX transport unchanged |
| D02 | PASS_NEW | Upgrade: accepted queue ID retained across cold runtime replacement, original message delivered once |
| D03 | PASS_RETAINED | H: DNS/451 recovery drains controlled message; same native retry and final-250 responsibility, P corroborates current direct-MX transport |
| D04 | PASS_NEW | Upgrade/P: actual container recreations preserve storage, queued responsibility and received messages |
| D05 | PASS_NEW | BK: native dsync folders/attachments/flags/dates;6000-message backup with inventory above1MiB; protected content/owner/mode/date seals and corruption refusal for an IMAP Archive/lock folder |
| D06 | PASS_NEW | BK: reverse dsync to recovery and original mailbox, bytes/flags/dates compared; unrelated boxes unchanged; final sealed snapshot restored after renewal/upgrade |
| D07 | PASS_NEW | RB: invalid native key prevents activation; real CLI rollback selects previous candidate, retains storage and restores SMTP/IMAP access; laboratory scope only |
| E01 | PASS_NEW | N: actual127.0.0.1 publications25/465/587/993, closed110/143/995; staged IPv4/IPv6 rules pass native nft syntax check |
| E02 | PASS_NEW | N: private listener binds bridge gateway, unallocated source denied; no public/wildcard private publication |
| E03 | PASS_NEW | N: no host bindings for policy/signer/scanner/cache; controller disabled and control network internal |
| E04 | PASS_NEW | U: SMTP465/587 and IMAPS restrictions, parallel invalid attempts, same-IP other-account access, expiry/recovery |
| E05 | PASS_RETAINED | H: account-rate-limit-refuses/other-account-unaffected/rate-limit-survives-policy-restart; send-rate algorithm and persisted account counters unchanged by separate auth admission/filter additions |
| E06 | PASS_NEW | N/TLS: trusted synthetic chain, wrong name/untrusted issuer refused, real renewal and endpoint probes; public trust/ACME transaction not claimed |
| E07 | PASS_NEW | P: one outgoing signature and native OpenDKIM verification for465/587; R: receiving valid/tampered signature behavior |
| E08 | PASS_NEW | R: SPF pass/fail/tempfail; DKIM pass/tamper/absence; aligned SPF/DKIM; DMARC none/quarantine/reject; forged Authentication-Results removed |
| E09 | PASS_NEW | S: complete stdout/stderr scans for actual fixture credentials/key markers, final package membership scan and source review; not a new scan of all historical Git |
| E10 | PASS_NEW | R: operational Rspamd/Redis, GTUBE, legitimate mail, hosted spoof under DMARC none and scanner-outage temporary refusal |
| F01 | PARTIAL | Public Oxymot contact form remains a demonstration. No complete deployed form-to-IMAP path is available or invented; historical adapter proof is not promoted |
| F02 | PARTIAL | No available complete Oxymotion business mail workflow; an SMTP adapter is not treated as a business qualification |
| F03 | PASS_NEW | G: actual fresh Ghost setup/password-reset API transaction, accepted SMTP and received IMAPS message with one DKIM signature |
| F04 | PASS_NEW | Generic standard-library SMTP client through private1587 and public-service465/587 |
| F05 | PASS_NEW | G/P: submitted messages actually read in IMAPS; BK recovery reads corroborate persistence |
| F06 | PARTIAL | Generic and Ghost paths use the internal relay without a directly configured external SMTP provider; full Oxymot/Oxymotion path remains unqualified |

## Residual limitations

- Complete Oxymot/Oxymotion business integrations need the actual components before
  their individual application cutovers. They do not block generic mail capacity.
- Domain/key lifecycle requires short cold maintenance. Account/password/alias
  changes use the existing registry mechanism; affected sessions are revoked.
- IPv4 mail only. IPv6 mail ports remain denied and no AAAA is published.
- Local backup copies require the ordinary off-host backup/retention policy for
  disk-loss recovery. Native qualification includes6000 messages, not an unlimited
  capacity/performance guarantee. The inventory transport is bounded at64MiB and
  the hashing helper at256MiB; limit failures are explicit, not partial successes.
- External forwarding/SRS/ARC is deferred. Public exposure, DNS/PTR activation,
  trusted public-issuer renewal, reputation and deliverability are MAIL-07B work.
- Rollback is qualified in controlled Docker conditions, not claimed proven on
  production. Older interrupted MAIL-07 transport evidence remains interrupted.

Local validation:439 unit tests,24 contracts, zero lint errors/new findings
(23 existing warnings), zero npm audit vulnerabilities, closed packed consumer,
31 security-evidence tests, and Debian5 profile plus19 administrative tests.
Exact-head hosted CI is read back on the PR; no SonarCloud/CodeQL result is inferred
from unrelated checks and no workflow, exclusion or quality threshold is relaxed.
