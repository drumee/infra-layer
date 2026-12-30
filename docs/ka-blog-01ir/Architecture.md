# Architecture and explicit flow policy

```mermaid
flowchart LR
  G[Ghost: SMTP client] -->|127.0.0.1:1588, same network namespace| L[Unprivileged Node byte connector]
  L -->|AF_UNIX, SO_PEERCRED UID 23100| C[Somanos host connector UID 23101]
  C -->|wg-infra: 10.200.0.2 to 10.200.0.1:1588| S[Oxymot host connector UID 23101]
  S -->|local private Docker IP 10.77.7.254:587| P[Existing Postfix submission]
  P --> A[Existing Dovecot SASL and policy]
  P --> D[Existing OpenDKIM and direct MX delivery]
```

STARTTLS runs **between Ghost/Nodemailer and Postfix**. The three intermediate
processes forward bounded bytes and neither terminate TLS nor receive a mail
password. The host connector is an application consumer, not a network router.
Ghost is not a WireGuard peer. Existing /32 AllowedIPs, routes, Docker networks,
public listeners, forwarding settings, DNS and MX remain unchanged.

## Proposed production parameters

| Parameter | Somanos | Oxymot |
|---|---|---|
| Public transport address | 159.173.81.93 | 15.235.100.230 |
| Private WireGuard address | 10.200.0.2/32 | 10.200.0.1/32 |
| Existing transport UDP port | 51821 | 51820 |
| OS interface | ens16 | ens3 |
| Host connector UID | 23101 | 23101 |
| Link-only UID/group | 23100 | reserved, not an SMTP login |
| New TCP listener | Ghost namespace loopback:1588 only | WireGuard IP:1588 only |
| Upstream | exact 10.200.0.1:1588 | exact 10.77.7.254:587 on br-2ba4acd85227 |

Refresh the actual Docker route/interface and UID availability before deployment.
The backend is Postfix's **existing static edge address**, not its dynamic control
address, host public port, or private 1587 submission ACL. The latter explicitly
rejects its gateway: broadening it would create an unnecessary authorization change.

## Flow matrix

| Source | Destination | Protocol / authorization | Result |
|---|---|---|---|
| Somanos public endpoint | Oxymot public endpoint | Existing exact UDP tuple, WireGuard authentication | Existing transport, unchanged |
| Designated host UID on Somanos | 10.200.0.1:1588 | TCP over wg-infra | New, narrowly granted |
| Oxymot host UID | 10.77.7.254:587 on exact bridge | Local TCP client consumption | New, narrowly granted |
| Oxymot connector | Somanos connector | Established response only | Allowed |
| Existing diagnostics | Opposite /32 | Existing bounded ICMP | Unchanged |
| Other local UID | Private SMTP listener | New connection | Denied |
| VPN peer | SSH, other SMTP, database, administration or Docker | Any unapproved application flow | Denied |
| Either VPN peer | Third network / Internet transit | Forwarded traffic | Denied |
| Connector UID | Public SMTP / alternative target / IPv6 | Outside exact exceptions | Denied |

`deployment/blog01ir/vpn.py` adds an optional typed `smtp_flow` to the accepted
runtime. `deployment/vpn/` stays unchanged. Owner/digest drift checks remain in
force: removal and reinstallation use owned runtime operations, never forged
firewall-owner files. The added Oxymot anchor has an explicit task-owned comment.
OUTPUT runs at -150 only for the new flow so conntrack can recognize established
TCP replies. A preceding exception permits **only the existing outer UDP tuple**:
WireGuard's encrypted packet can inherit the inner socket UID. It does not allow
public TCP SMTP. No NAT, forwarding rule or sysctl enablement is introduced.

## Sender-only domain, not a second mailbox host

Current native account validation assumes a local receiving mailbox for From.
Somanos currently receives through OVH. Adding it as a local receiving domain
would divert replies and is rejected as the design. The minimal SDK extension
adds a distinct `sender_domains` role with DKIM coverage and exact account grants.
Mailboxes and aliases remain confined to receiving domains. Existing Oxymot
accounts retain their authorization semantics and default 60/minute limit.
The dedicated identity is `ghost-somanos`, with exact From/envelope
`contact@somanos.com`, proposed 10 transactions/minute, 100/rolling 24 hours,
5 recipients/transaction. Native domain/account guards remain enabled.

## Lifecycle ownership

Ghost/sidecar operations never call provider backup, restore, stop, restart,
Compose, image replacement or host-identity administration. Host connector units
have no Requires/PartOf dependency on Ghost, Docker, WireGuard or mail services.
Provider enrollment is a **separate explicit SMTP-owner maintenance operation**.
The existing native sealed domain/runtime transition requires a cold provider
window and can recreate its stopped containers. This is a material future impact,
not an action performed here or an automatic Ghost lifecycle hook. Its exact
window and complete provider receipt must be approved at production reception.
