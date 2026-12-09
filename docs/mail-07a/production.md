# Production preparation and rollback — do not apply

Public activation is not implemented by the private-target contract. Complete the
missing incoming filtering/domain/forwarding work and require successful exact-head
quality gates before proposing a frozen deployment. A laboratory acceptance flag
does not authorize a public service. The new exposure module emits a review-only
profile, not an installer or a host firewall policy replacement.

```js
const {planMailExposure} = require('@drumee/infra-layer/mail-service/exposure');
// reviewedSpec selects listener addresses/enabled flags explicitly.
const profile = planMailExposure(reviewedSpec, {
  published_ports: {smtp25:25, submissions465:465, submission587:587, imaps993:993}
});
// Review profile; there is deliberately no apply operation.
```

| Network rule to stage | Scope |
| --- | --- |
| Allow TCP25,465,587 to Postfix and993 to Dovecot | Only approved listener IPs/interfaces; translated host ports explicitly reviewed |
| Deny TCP110,143,995 | Host INPUT and container FORWARD paths; do not rely on absence of host listeners alone |
| Allow private submission only from allocated application sources | Exact private bind + namespace input filter + SMTP TLS/AUTH; deny all other sources |
| Deny control-plane reachability | No policy10001..10004, signer8891, LMTP/auth socket, database or admin publication |
| Docker DNAT rules | Review original destination IP/host port before Docker ACCEPT and target container port after DNAT; host INPUT alone is insufficient |
| SMTP egress | Qualification: internal networks only. Production direct TCP25 requires separate authorization and connectivity verification |

Merge these rules into the host's actual firewall manager, preserving unrelated
website/SSH rules. Do not load a generic `flush ruleset`, rely on a Docker-wide
allow rule or treat this table as an applied firewall. Network bindings and host
firewall must be reviewed together against the frozen target configuration.

## DNS/TLS worksheet

| Record / control | Prepared value / condition |
| --- | --- |
| A | Approved mail FQDN -> approved stable public IPv4; allocate out of band |
| AAAA | Do not publish: current runtime is IPv4-only; separately qualify IPv6 first |
| MX | Hosted domain -> approved mail FQDN, **only after reception validation** |
| SPF | One merged record authorizing all retained providers and selected outbound IP; do not publish multiple SPF records |
| DKIM | Public key derived from each approved domain's production key at SELECTOR._domainkey.DOMAIN; no fixture keys |
| DMARC | Initially monitoring with an approved monitored report owner; strengthen after alignment/traffic review |
| PTR | Provider-managed reverse of outbound IPv4 -> mail FQDN; forward A must agree with EHLO |
| TLS | SAN=approved FQDN, trusted full chain, protected key, expiry monitoring, scheduled issuance and validated reload/rollback |
| TCP25 | Provider/product incoming/outgoing permission and actual connectivity checked separately; no Internet SMTP test in MAIL-07A |

No public DNS/PTR lookup from an older audit is a current rollback value. Snapshot
current authoritative records, TTLs and provider configuration immediately before
any later approved change. Do not substitute example addresses into production.

## Three independent cutovers

1. **Applications:** qualify private connector/source/account grants with a
   controlled sink, freeze config and retain old relay credentials/state. Select
   local-delivery semantics explicitly: an outbound-only relay must not capture
   existing provider-hosted own-domain recipients. SMTP acceptance alone is not
   final delivery. No provider removal is part of this mission.
2. **Internet outbound:** separately approve egress, PTR/SPF/DKIM/TLS and controlled
   recipients, validate final remote acceptance/headers, monitor queue/reputation.
   Do not infer this from synthetic direct-MX success. No automatic smarthost
   failover; interrupted MAIL-07 cold switches remain unqualified.
3. **Public reception:** stage listeners/firewall/certificates first, validate
   external controlled receipt, unknown-recipient/no-relay and IMAPS, then and only
   then change MX. Keep the existing provider through TTL propagation and reconcile
   late deliveries. No real account or MX was changed in this mission.

Mailbox migration is a separately approved cold or incremental IMAP transfer
with source inventory, quota/UID/flags validation and per-box reconciliation.
Do not destroy or relocate existing mounted data, authority databases or backups.
Keep both providers and credentials during coexistence, and document uncertain
recipient outcomes before retrying an application operation.

## Rollback

Freeze new submissions and reconcile already accepted queue IDs first. Restore
the reviewed previous application SMTP configuration without replaying accepted
messages. Restore previous public bindings/firewall from the captured target
snapshot; retain queues and data. For reception, restore captured former MX/TTL
and continue monitoring both providers until outstanding responsibility drains.
Do not downgrade registry credentials or restore a stale whole database as a
configuration rollback. Use the existing fenced MAIL-05 recovery contract for an
approved storage recovery; MAIL-07 route journal recovery needs separate closure.
