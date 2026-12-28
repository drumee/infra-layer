# INFRA-VPN-01 — Architecture

This is an isolated candidate for administrative reception. No VPN package, key, interface, route, firewall rule or unit has been installed on either production VPS. Production deployment requires both explicit candidate/plan approval and closure of the MAIL-07C-R scheduled observation.

## Independent infrastructure service

WireGuard runs natively in each Linux host kernel. Python 3, iproute2 and nftables already exist; only Debian `wireguard-tools=1.0.20210914-3` is proposed for installation, with no kernel/DKMS/metapackage or global update. Refresh the APT simulation before approval/execution and stop if it would replace unrelated packages. There is no Docker dependency in the runtime and no application/provider lifecycle command.

```mermaid
flowchart LR
 B["Somanos · 10.200.0.2/32"] -->|"IPv4 UDP · initiated by Somanos"| A["Oxymot · 10.200.0.1/32"]
 A ---|"authenticated/encrypted point-to-point"| B
 A --- F["ICMP only · application and transit deny"]
 B --- G["ICMP only · application and transit deny"]
```

| Parameter | Oxymot | Somanos |
|---|---|---|
| OS hostname, preserved | oxymot-fr | somanos-com |
| Public IPv4 | 15.235.100.230 | 159.173.81.93 |
| Existing public interface | ens3 | ens16 |
| Tunnel interface | wg-infra | wg-infra |
| Tunnel address | 10.200.0.1/32 | 10.200.0.2/32 |
| Only AllowedIPs | 10.200.0.2/32 | 10.200.0.1/32 |
| Local UDP socket | 51820 | 51821 |
| Configured remote endpoint | None; learns authenticated initiator | 15.235.100.230:51820 |
| Unsolicited public ingress | Only Somanos IPv4, source UDP 51821 | Denied; only established return tuple from Oxymot UDP 51820 |
| PersistentKeepalive | 0 | 25, conditional on the qualified established-only return policy |
| MTU | 1420 | 1420 |

The client has a UDP socket but no unsolicited public entrypoint. The server requires the exact source IPv4/port and correct WireGuard peer key. Source address filtering alone is not authentication. `AllowedIPs` is validated as a single exact private IPv4 /32; there is no 0/0, ::/0, DNS setting, general route, NAT, sysctl modification or automatic Docker change.

The client firewall only admits return packets on an established tuple. An idle-state test must demonstrate the need for refresh before enabling keepalive. The official quickstart describes this requirement for stateful firewalls as well as NAT; no unneeded keepalive is enabled on Oxymot. The health probe is diagnostic, not an application connection or restart mechanism.

## Separate identities and policy

Machine identity, OS hostname, public network identity, maintenance authorization and WireGuard public-key identity remain distinct. The generic runtime never reads/changes hostname, cloud-init, SMTP authorization, TLS, DNS/PTR/EHLO or provider accounts. A hostname change does not require key rotation. Address changes require independent review of endpoint/source filters on both peers, not hostname or SMTP identity changes.

The six OX lifecycle requirements relevant here are: infrastructure owns its state; no consumer/provider backup/restore/restart is called; recovery covers only this operation; health observes rather than operates consumers; stopping/removing the tunnel leaves consumers intact; future service consumption requires explicit authenticated flow policy. This is a task-level mapping, not a claim that the complete Ox-OS platform satisfies every separately numbered invariant.

Production IPv4 addresses are currently DHCP-configured, not proven immutable. They match prior production references, but provider allocation stability must be confirmed. No dynamic endpoint/DNS fallback is implemented. IPv6 production routes and firewall policy remain unchanged; the tunnel transport and inner routing are deliberately IPv4-only, with an inet-family fence preventing IPv6 bypass through the tunnel.

## Generic versus deployment-specific

`deployment/vpn/vpn.py` and the four systemd units are generic. Example JSON/NFT files contain only reviewed VPS parameters; peer public keys are deliberately null and the examples refuse activation until completed. Private keys are generated separately on each target only after approval. Flow authorization is an independent policy layer: this version permits diagnostic ICMP only and must not be used to connect Ghost or expose SMTP/backups.

The implementation is AGPL-3.0-only within Infra Layer. No code is automatically transferred into Ox-OS. Destination licensing, reuse rights, integration and qualification require a separate decision. WireGuard/tools retain their own upstream licences.

References: [WireGuard overview](https://www.wireguard.com/), [official quickstart](https://www.wireguard.com/quickstart/), [wg(8)](https://git.zx2c4.com/wireguard-tools/about/src/man/wg.8). No cryptographic security claim is derived from the laboratory capture: the bench checks normal authenticated transport and routing/filter correctness.
