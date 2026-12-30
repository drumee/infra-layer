# INFRA-VPN-01 — Operations and rollback

The exact received candidate was installed on both VPS on 30 December 2026. See [production qualification](INFRA-VPN-01-Production-Qualification.md) for fingerprints, evidence, reservations and the unchanged accepted payload. These procedures operate only the owned VPN components.

## Observe without operating consumers

```sh
systemctl status infra-vpn.service infra-vpn-firewall.service infra-vpn-health.timer
journalctl -u infra-vpn.service -u infra-vpn-health.service
wg show wg-infra latest-handshakes
wg show wg-infra allowed-ips
ip route get 10.200.0.2  # Oxymot; use .1 on Somanos
nft list table inet infra_vpn
```

Never collect `wg showconf` or a dump containing private material. Root profile/key/state remain protected; routine logs expose bounded error codes and public status only. Health sends one interface-bound ICMP probe, checks handshake freshness, exact AllowedIPs and own firewall integrity. A down tunnel or drift reports failure; it does not restart services, alter policy or trigger backups. The health timer has no consumer dependencies and no external alert/paging service is introduced.

A stopped tunnel retains the firewall fence and peer-address kill switch. To restart only the tunnel, use `systemctl restart infra-vpn.service`. To change reviewed firewall policy, stop the owned tunnel first, preserve its own recovery files, apply the exact new reviewed policy and test before starting. Never disable a consumer or provider to repair the VPN.

## Configuration backup and restore

Before installation/change, capture protected local copies with file hashes, owners, modes, xattrs and exact selected nft rows/handles, interface/route/rule/default state, package plan and public key fingerprints. Record the owned policy intent/digest. Preserve any pre-existing file at a proposed destination and stop on collision. Do not export WireGuard private keys. Off-host public recovery evidence and canonical artifact manifests must be verified, while local keys remain on their originating machine.

Restore only the VPN's approved profiles, own units and local key/state under root-only permissions. Do not replay an old whole-machine nft dump: it could overwrite Docker/SMTP changes. Reconcile only the owned table and exact identified anchor. An absent policy marker or unknown same-name interface/table requires investigation, not force deletion. Restore a key only if it has not been revoked/compromised.

## Remove interconnection

1. Record current status, public availability, routes, Docker identities and neighbour/timer results. Keep the public SSH session and tested provider console available.
2. Stop/disable **only** `infra-vpn-health.timer` and `infra-vpn.service` on both hosts. No consumer timer or application is touched.
3. Check `wg-infra` is absent, exact peer host routes disappeared, existing defaults/rules and Docker networks remain unchanged. The firewall kill switch still protects peer-address traffic.
4. Stop/disable only `infra-vpn-firewall.service`; its guarded teardown removes only the owned table and identified anchor by actual handle. It refuses to remove the fence while the interface exists.
5. Verify existing input policy, public SSH/web/SMTP/IMAPS, routes, containers and scheduled backups/monitoring. Never restart SMTP/Docker/Ghost or reboot a VPS for this rollback.
6. Remove only manifest-owned new unit/launcher/profile/state files after reception; restore exact preimages where appropriate. Preserve encrypted/local recovery evidence and keys until retention/revocation decisions. Do not delete unrelated keys or networking files.

Optional package removal is a separate reviewed APT simulation: do not run autoremove or remove a pre-existing tool. A provider firewall rule, if separately authorized, is removed only by its recorded identity. No DNS/PTR/EHLO/certificate change is involved.

## Future changes

A public IP change requires fresh public identity/routing evidence and coordinated exact endpoint/source-filter update; both peers may be temporarily unavailable while policy is updated. There is no automatic broadening/fallback. A new hostname alone changes nothing in the VPN.

Adding a peer, IPv6 tunnel, subnet, forwarding, NAT, application port or PSK is outside this exact one-peer contract. Prepare a new flow/security/licensing/qualification review first. Future consumers use retryable authenticated service contracts rather than lifecycle dependencies on WireGuard; their backups/restores/restarts must not operate this infrastructure service.

Retention uses the unchanged canonical `tooling/artifacts.py` / `artifacts-cleanup`, preview-first. Pinned, active/resumable, qualification-required and recovery-required runs are ineligible for deletion. This lot performs no retention deletion.
