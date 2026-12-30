# INFRA-VPN-01

**Production deployed: `INFRA_VPN_01_PRODUCTION_PASS_WITH_RESERVATIONS`.** See [production reception and thirty controls](INFRA-VPN-01-Production-Qualification.md). The [actual MAIL timer gate](MAIL-Timers-Verification-20261230.md) and [targeted abandoned-CRM cleanup](OXY-CRM-CLEANUP-01-Qualification.md) passed before deployment. Both real health timers succeed; no full production VPS reboot was performed.

- [Audit](INFRA-VPN-01-Audit.md)
- [Architecture and addressing](INFRA-VPN-01-Architecture.md)
- [Security and exact flow matrix](INFRA-VPN-01-Security.md)
- [Qualification and exact candidate reception](INFRA-VPN-01-Qualification.md)
- [Production runbook](INFRA-VPN-01-Production-Runbook.md)
- [Operations and rollback](INFRA-VPN-01-Operations-Rollback.md)
- [Public delivery manifest](delivery-manifest.json)

Generic runtime and units are under `deployment/vpn/`; laboratory and read-only qualification tools are under `tooling/vpn/`. Do not install laboratory helpers or example null peer keys on production. No Ghost/SMTP/backups are connected by this lot.
