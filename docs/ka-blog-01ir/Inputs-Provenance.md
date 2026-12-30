# Inputs, retained failures and paused laboratory

| Input | Exact reference |
|---|---|
| Branch starting point | a3bb727c72c7c2b4c32e9649805a27b99e655830 |
| Frozen installed SDK reference | f2d6f5dc2536f8a9c5079a64f4322d948443adf3 |
| Frozen producer | b59220b9bac5e2f0ea6e465c05b64c7446087f59 |
| Accepted VPN source / reception | 2fe594a041756129aeb50baee223335c5df35d61 / c18f31c |
| Ghost image | ghost:6.85.1-bookworm@sha256:ed828750b117c82aa6d35fcb65e8581df2ac68a1820bc4cd10a0d81df1449295 |
| Actual Ghost-shipped Nodemailer 10.6.7 input tar | SHA-256 64d2ad8f80dbfa6286d98a3d8d258773580584152f2f8b1f1542f80eb30b8142 |
| Lab-only wireguard-tools 1.0.20210914-3 Debian package | SHA-256 4fc58e193786a86465596c83ebfc10bfcb5241b918e9a4b60113f62e98046fe1 |
| Native mail fixture image | sha256:3546368680df24c7cb098e98081057239dc29ab3a925ae0d9c57213b2938f72d |
| Native diagnostic client image | sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b |
| Node transport fixture image | sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36 |

Nodemailer (MIT) was read-only extracted, dereferencing its installed symlink,
and used only as a private lab input. It is not vendored in the handoff archive.
An initial symlink-only archive is retained as a failed input. The guest has no
general Internet route; failed APT/DNS attempts were not repaired by widening
connectivity. The exact Debian tools package was transferred to the isolated
guest only. No production package installation or extra resource purchase occurred.

The unit packaging inventory initially exposed three already tracked standalone
host-identity Python capsule files entering npm's broad capabilities allowlist.
The prototype explicitly lists the existing package capability directories instead;
tests were not weakened and no npm package was published. Missing test dependencies
were installed locally with the existing lock. A later redirected runner attempt
failed in the restricted execution context; the direct `npm test` run passed
450/450 and its complete log is retained separately. No global audit-fix/update.

Kernel tests exposed two necessary flow details: conntrack must precede the new
OUTPUT TCP state check, and encrypted WireGuard transport may inherit the inner
socket UID. Exact UDP tuple exemption and OUTPUT -150 were qualified in the VM.
Other retained harness failures concern explicit directory modes under umask 077,
canonical runtime pointer selection, early readiness observation and staging the
original rollback runtime. Failures are not relabelled as successful receipts.

Only the twelve specifically owned `blog01ir-*` fixture containers were paused
(eight running plus four already stopped). Their volumes/data/configs/keys remain.
The two lab connector units and new tunnel/flow were stopped using their own
operations; the isolated namespace remains for resumption. All old VM neighbor
identities/start times, host defaults and forwarding settings are preserved. No
VM or production VPS reboot occurred. The complete pause receipt and guest
evidence tar are retained on testbox; the run stays pinned/resumable.

Final read-only public observation from testbox at 20:05:03 UTC on 30 December
2026: Oxymot, Somanos root and `/blog/` HTTP 200; trusted SMTP STARTTLS TLS1.3
and IMAPS TLS1.3/NOOP pass, with the original certificate hash. Authentication
attempts and real sent messages: zero. Selected container configuration, routing
rules, firewall chains and Postfix settings/services match the initial audit.
Only Somanos IPv6 RA expiry countdowns changed by one second; route prefixes,
gateways/interfaces/metrics are unchanged. See `production-preservation.json`
and `qualification-public.json`. No assertion of identical raw counters or lease
countdowns is made.
