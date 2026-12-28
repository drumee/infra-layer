# INFRA-VPN-01

**Candidate accepted and conditionally authorized. Production is blocked only at the unfulfilled MAIL-07C-R gate; no VPN is installed.** See [current production qualification status](INFRA-VPN-01-Production-Qualification.md).

- [Audit](INFRA-VPN-01-Audit.md)
- [Architecture and addressing](INFRA-VPN-01-Architecture.md)
- [Security and exact flow matrix](INFRA-VPN-01-Security.md)
- [Qualification and exact candidate reception](INFRA-VPN-01-Qualification.md)
- [Production runbook](INFRA-VPN-01-Production-Runbook.md)
- [Operations and rollback](INFRA-VPN-01-Operations-Rollback.md)
- [Public delivery manifest](delivery-manifest.json)

Generic runtime and units are under `deployment/vpn/`; laboratory and read-only qualification tools are under `tooling/vpn/`. Do not install laboratory helpers or example null peer keys on production. No Ghost/SMTP/backups are connected by this lot.
