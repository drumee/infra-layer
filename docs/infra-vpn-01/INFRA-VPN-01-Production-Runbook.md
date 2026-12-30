# INFRA-VPN-01 — Production runbook and mandatory gate

The accepted exact candidate was deployed on 30 December after the actual scheduled MAIL gate and targeted abandoned-CRM cleanup passed. See [the production reception](INFRA-VPN-01-Production-Qualification.md), verdict `INFRA_VPN_01_PRODUCTION_PASS_WITH_RESERVATIONS`. The steps below remain the reproducible initial-installation procedure, not authorization to overwrite an existing deployment.

**Initial installation gate.** Explicit candidate reception and conditional deployment authorization were received and the real December 29/30 scheduled MAIL backup/monitor/off-host-copy evidence was verified. For a future reinstall/change, revalidate the exact approved scope, profile, key-generation/exchange workflow and current neighbour baseline. An enabled timer or manual success alone is insufficient. This VPN lot does not close or modify MAIL qualification.

## Preconditions and rescue

- Refresh both read-only audits and external HTTP/SMTP/IMAPS checks. Compare machine hostnames, defaults/rules, normalized firewall policy, containers/start times, Docker networks, DNS/NSS, provider IPs, resources and all neighbour timers.
- Confirm usable OVH console/KVM or approved rescue for each VPS, independent of SSH. Keep a public SSH session open; launch no network change without proven access to a recovery path. Rescue reboot requires separate authorization and is not authorized by this plan.
- The owner confirms the provider firewall is inactive and both KVM consoles are available. Reconfirm this state and usable access; no provider rule change is currently proposed. Approve any newly necessary exact UDP entries separately. Do not reuse DNS API credentials or modify public DNS.
- Verify no overlap/route/interface/UDP port/path/table/anchor ownership collision. Both DHCP public addresses must still equal the approved profile. Check `ip route get` source/interface to the other peer.
- Re-simulate installing only `wireguard-tools=1.0.20210914-3` with `--no-install-recommends`. Stop if package candidates/digests or unrelated changes differ. No backports/metapackage/DKMS/kernel update or reboot is implied.
- Verify the reviewed bundle and all member hashes against the received commit; exclude test helpers, VM tools, reports and secrets from installation.

## Local preparation after approval

Create root-owned `/usr/local/lib/infra-vpn` (0755), `/etc/infra-vpn` and `keys/` (0700), `/var/lib/infra-vpn` (0700), only if their reviewed paths are new/unowned and conflict-free. Install only `vpn.py` as root 0755, the four units as root 0644 and the appropriate completed public profile as root 0600. These paths/units are the complete runtime footprint; no app configuration is edited.

Generate the key locally on each machine:

```sh
/usr/local/lib/infra-vpn/vpn.py keygen
```

The JSON profile may contain a null peer public key for this **keygen-only** operation. Exchange only the printed public keys and decoded-key fingerprints over authenticated administrative SSH, then complete each approved profile with the verified generated peer key. The private key never leaves its originating host. Public profiles have exact /32 AllowedIPs derived by the runtime, no configurable general route.

Preserve local own-file recovery copies and public off-host evidence before activation. Validate unit files with `systemd-analyze verify`; perform daemon-reload only after successful validation. Run `vpn.py rules` and compare against approved own-table/anchor rules; syntax-check with nftables before activation. The runtime checks/applies its own atomic batch and refuses unowned collisions. Do not manually load the example nft files as a substitute for ownership tracking.

## Bounded activation

1. Capture the final before-state and recovery checksums. Keep the confirmed KVM console usable throughout activation. The own-only rollback commands below can be executed there if SSH is lost; no unqualified automatic watchdog is installed.
2. Start the own firewall service, then own VPN service on Oxymot. Confirm only the exact new UDP exception and owned table; server cannot initiate to an unlearned endpoint.
3. Start the own firewall and VPN services on Somanos. Run its interface-bound health probe to establish the connection. Require trusted peer public-key agreement, a fresh handshake and the expected private route/source in both directions.
4. Test ICMP both ways, exact firewall counters, application denies/Docker isolation, preserved defaults/rules/sysctls and public services. Negative/disruption/rotation tests already qualified in isolation must not be injected into production without separate approval.
5. Enable only the own VPN/firewall units and health timer after acceptance. Confirm no dependency on Ghost, MySQL, SMTP, Docker or their backup/monitor timers. Enablement is not proof of persistence through a VPS reboot.
6. Export sanitized production receipts, local own recovery checksums, public availability, keys' public fingerprints, interface routes/handshake and current timer results. Keep private keys/configuration and raw host evidence out of Git.

No production reboot is authorized. If actual boot persistence must be observed, propose a distinct maintenance window with neighbour/queue evidence and explicit approval first. On an unexpected mismatch, stop and use the own-only rollback; never change hostname, public mail identities, DNS, a default gateway, Docker networks or broad firewall policy to make the tunnel work.

The future SMTP/backup connection is a separate lot and remains denied by this profile. A VPN handshake alone is not SMTP service qualification or authorization.
