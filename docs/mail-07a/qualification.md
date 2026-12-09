# Requested qualification matrix

PASS means a fresh controlled observation, not Internet/public exposure. HISTORICAL
is scoped retained evidence and does not fill a missing current test. BLOCKED and
PARTIAL remain open. No GUI mail client was tested. The 64 native observations are
available in [native-summary.json](native-summary.json); one observation can support
multiple requirements and several observations have the same legacy label.

| ID | Status | Evidence / limitation |
| --- | --- | --- |
| A01 | PASS | primary-and-alias-read-in-contact |
| A02 | PASS | unknown-local-recipient-denied-at-rcpt |
| A03 | PASS | anonymous-relay-denied |
| A04 | PASS | both-app-accounts-deliver-via-mx25 (465) |
| A05 | PASS | both-app-accounts-deliver-via-mx25 (587) |
| A06 | PASS | submission-requires-authentication |
| A07 | PASS | old-smtp-password-refused after rotation |
| A08 | PASS | auth-before-tls-refused;465-requires-tls-first-byte |
| A09 | PASS_PROTOCOL | Fresh authenticated1587 with authorized MAIL FROM; real app adapters remain historical |
| A10 | PASS | private_unapproved_source_refused, source10.244.57.200 |
| A11 | PASS | account-envelope-grant-enforced;account-header-grant-enforced |
| A12 | PASS | controlled MX witness and IMAPS delivery |
| B01 | PASS | second-domain-imaps-delivery |
| B02 | PASS | second-domain-imaps-delivery |
| B03 | PASS | imap_invalid_refused |
| B04 | PASS | primary-and-alias-read-in-contact |
| B05 | PASS | imap-create-folder;imap-rename-folder;imap-delete-folder |
| B06 | PASS | imap-set-seen;imap-concurrent-seen-visible |
| B07 | PASS | imap-copy-message;imap-expunge;imap-moved-message-readable |
| B08 | PASS | imap-concurrent-seen-visible |
| B09 | PASS | pre_restart_message_retained after actual container recreation |
| B10 | PASS | imap-cross-mailbox-path-denied;cross-domain-mailbox-isolation |
| C01 | PASS_INITIAL_ONLY | two domains in fresh sealed spec; dynamic add/delete missing |
| C02 | PASS_INITIAL_ONLY | two boxes per domain via prepared registry, not CLI create replay |
| C03 | PASS | same-domain-account-isolation |
| C04 | PASS | cross-domain-mailbox-isolation |
| C05 | PASS | primary-and-alias-read-in-contact |
| C06 | BLOCKED | external redirection absent; aliases target stable local mailbox UUIDs only |
| C07 | PASS | imap-append-quota-hard-limit;lmtp-full-quota-tempfails-and-queue-persists |
| C08 | PASS | registry-generation-activated;old-smtp-password-refused;rotated-imap-password-retains-mailbox |
| C09 | HISTORICAL | MAIL-03 administrative disable/tombstone proof, not freshly replayed |
| C10 | PASS | native-dkim-verifies;second-domain-distinct-dkim-verifies with different key/selector |
| D01 | PASS | mx-451-retains-deferred-message |
| D02 | PASS | ordinary-stop-start-preserves-queued-quota-message |
| D03 | PASS | dns-recovery-drains-controlled-message;451 recovery |
| D04 | PASS | ordinary-stop-start-preserves-queued-quota-message |
| D05 | HISTORICAL_SCOPED | MAIL-05 cold full checkpoint; no current mailbox-only backup proof |
| D06 | HISTORICAL_SCOPED | MAIL-05 frozen replacement-storage restore; no fresh per-box selective restore |
| D07 | BLOCKED | MAIL-07 route campaign interrupted; production route rollback not qualified |
| E01 | PASS_LAB | internal-networks-no-host-publications;closed-port-110/143/995; not public firewall proof |
| E02 | PASS_LAB | no host publications; internal networks; older private-source firewall proof |
| E03 | PASS_LAB | policy/signer control network without host publication |
| E04 | HISTORICAL_SCOPED | Dovecot penalties/connection limits retained; no fresh brute-force campaign |
| E05 | PASS | account_rate_limit_refuses;other_account_unaffected;rate_limit_survives_policy_restart |
| E06 | PASS_LAB | wrong-peer-name-refused;untrusted-issuer-refused;trusted synthetic CA |
| E07 | PASS | native signature verification for both domains |
| E08 | BLOCKED | no receiving SPF/DMARC verifier or laboratory policy validation |
| E09 | PASS_SCOPED | Current fixture passwords/private-key markers absent from four service logs; new source reviewed; full historical Git is outside this scan |
| E10 | BLOCKED | recipient/admission checks are not an antispam engine |
| F01 | HISTORICAL_SCOPED | MAIL-07 actual adapter result; not current-archive end-to-end replay |
| F02 | HISTORICAL_SCOPED | MAIL-07 inert SMTP adapter result; no live business workflow claimed |
| F03 | HISTORICAL_SCOPED | MAIL-04/07 actual Ghost fixture; not freshly replayed |
| F04 | PASS | Python standard SMTP client through unchanged packaged stack |
| F05 | PASS | primary and second-domain messages read via IMAPS |
| F06 | PASS_GENERIC_PATH | empty relayhost/direct-MX to controlled SMTP25 witness; app-specific path historical |
