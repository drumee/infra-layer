# OXY-CRM-CLEANUP-01 — Production qualification

**Verdict: `OXY_CRM_CLEANUP_01_PASS`.** Target: `oxymot-fr`, 15.235.100.230. Targeted removal completed on 30 December 2026 at 17:38:14 UTC. This cleanup did not modify the VPN. The separately authorized INFRA-VPN-01 deployment can resume against the refreshed twelve-container baseline.

## Inventory and exact scope

One abandoned Compose project was found: `oxymot-crm-prod`, owned by `debian`, configuration `/home/debian/oxymot-crm-prod/compose.json`. This was a **Twenty CRM** deployment, distinct from local EspoCRM and its remote backup storage. Compose labels identify services and working directory consistently. The four containers were already stopped approximately 26 hours before this intervention; the earlier unhealthy flags were retained historical health states.

| Removed container | ID prefix | Preserved image ID prefix | Dependency |
|---|---|---|---|
| `oxymot-crm-prod-worker-1` | `6d828a8d375a` | `119adc033a41` | CRM database/Redis/local storage |
| `oxymot-crm-prod-server-1` | `25fb536ba6b3` | `119adc033a41` | Same |
| `oxymot-crm-prod-db-1` | `a469294820a7` | `8c56a5f8982c` | Dedicated PostgreSQL data |
| `oxymot-crm-prod-redis-1` | `db61e635bf25` | `1a83f8503a70` | Dedicated Redis data |

Only these four exact inspected IDs were removed with `docker rm`, without `-v` or force. No stop was needed because all four were already exited. The exclusively owned, empty networks `oxymot-crm-prod_default` and `oxymot-crm-prod_frontend` were removed after rechecking labels and attached endpoints. No shared network was removed. All other network objects remained identical.

The deleted containers' `unless-stopped` restart policies cease to exist with those objects. The only discovered systemd integration, `oxymot-crm-backup.service` and `.timer`, remains preserved; its timer was already **disabled/inactive**, so no timer change or mask was needed. Unit/cron reference searches found no other automatic launcher for this project. Configurations and scripts are retained for deliberate recovery; they are not an enabled runtime.

## Data, configuration and backups retained

All Docker volumes and image IDs remain present and identical, including:

- `oxymot-crm-prod_db-data` (82,494,061 bytes including volume directory metadata).
- `oxymot-crm-prod_redis-data` (43,892,093 bytes).
- `oxymot-crm-prod_server-local-data` (899,393 bytes).

All **2,358 volume files** hash/size-match before and after. All **30 backup files**, including lock/manifest files in the scoped inventory, hash/size-match. Preserved directories on Oxymot:

```text
/home/debian/oxymot-crm-prod/
/home/debian/oxymot-crm-backups/                 # two remote Twenty snapshots
/home/debian/oxymot-crm-local-backups/           # two earlier local Twenty snapshots
/home/debian/backups/oxymot-espocrm-local/       # six encrypted EspoCRM snapshots
```

Local EspoCRM `/home/somanos/oxymot-espocrm-local` remains untouched and returns HTTP 200 on `127.0.0.1:18082`. Local `/home/somanos/backups/oxymot-espocrm-local` and testbox `/home/somanos/backups/oxymot-espocrm-local` were inventoried without content decryption or modification. Six replicated EspoCRM ciphertext hashes agree across the remote copies; the additional local-only 11:57:41 snapshot was not deleted or transferred. Earlier testbox `oxymot-crm-local` backups remain untouched. No prospect data, database record, image, volume or backup was deleted.

## Qualification and resources

| Check | Result and evidence |
|---|---|
| Abandoned runtime removed | PASS: 16 → 12 container objects; no remaining project container; two dedicated networks absent |
| Neighbours | PASS: all twelve other IDs, images, start times, state, health, mounts and restart policies unchanged |
| Oxymot, Somanos and both Ghost blogs | PASS: external HTTPS 200 on all four URLs at 17:38:40 UTC |
| SMTP/IMAPS | PASS: trusted TLS 1.3, EHLO 250, STARTTLS 220, IMAPS NOOP OK; no AUTH/DATA/message sent |
| Public mail identity | PASS: EHLO/PTR `mail.oxymot.fr`, same certificate SHA-256 `89c5fc44a59f2ef9344a6c2620d1700e2be86bd12a0fddc403b6643477a905ad` |
| MAIL backups/timers | PASS: all four unit texts unchanged; both timers active; actual scheduled backup remains successful; subsequent scheduled monitoring nominal with empty warnings/critical |
| Data and rollback inputs | PASS: all volumes/images, configuration hashes and 30 backup files unchanged; root-only recovery archive verified |
| Matomo | No Matomo container/service/vhost identified on these two VPS; no Matomo configuration changed. Guessed `matomo.oxymot.fr` fails hostname trust and `/matomo/` returns 404; these are not claimed as working Matomo endpoints. No Matomo functional qualification is inferred |
| Local EspoCRM | PASS: HTTP 200; no local lifecycle or data operation |

Resource samples (observations, not a causal benchmark): filesystem used **21,019,234,304 → 21,012,451,328 bytes**, a reduction of **6,782,976 bytes** (6.47 MiB). Host used RAM **2,263,347,200 → 2,290,237,440 bytes**; one-minute load **0.37 → 0.44**. Full per-container CPU/RAM samples are retained. Because the CRM was already stopped, **no active CPU/RAM saving is attributed to removal**. Large disk recovery was intentionally avoided by retaining data/images. The pre-existing unrelated `oxymot-v2-pull.service` failed state remains outside this cleanup; it is not concealed or reset.

## Rollback

The original Compose configuration, images and volumes remain in place. Full private inspect metadata and a root-only recovery archive are retained under the artifact path below. The archive has 13 members, SHA-256 `eb3f46e3b55e2e3a593e72b0b2255af2260bc4e96f84f6f8c78812702459e138`; its readability/member inventory was checked before removal.

For an explicitly requested recovery, first verify original config hashes and local image availability against the private inspect snapshot. Use a private Compose override mapping `server` and `worker`, `db` and `redis` to their preserved exact image IDs, rather than pulling mutable tags. Then:

```sh
sudo docker compose --project-name oxymot-crm-prod \
  -f /home/debian/oxymot-crm-prod/compose.json \
  -f /path/to/private-image-id-override.json create --pull never
```

This recreates stopped objects and dedicated networks against existing named volumes. Do not start them or enable the backup timer merely to reverse object deletion: the original pre-cleanup state was stopped/disabled. A later functional CRM restart requires a separate operational decision, including investigation of its earlier unhealthy checks. No destructive volume restore or unrelated service restart is part of rollback. Recovery feasibility was verified by `docker compose config --services`, preserved image/volume inventory and archive integrity; no unnecessary production recreation or isolated database restoration is claimed.

## Evidence and Git

[Expurgated before/after receipt](crm-cleanup-public.json); [scoped execution helper](../../tooling/vpn/crm-cleanup.py). Sensitive inspect/config/volume inventories stay out of Git.

Authoritative evidence: **Oxymot**, `/root/artifacts/infra-layer/OXY-CRM-CLEANUP-01/production-20261230-01/`, pinned completed; private recovery in `work/recovery-config.tar.gz` remains backup-protected. External evidence: **testbox**, `/home/somanos/artifacts/infra-layer/OXY-CRM-CLEANUP-01/production-20261230-01/`. Refreshed VPN baseline: testbox `/home/somanos/artifacts/infra-layer/INFRA-VPN-01/production-20261230-01/evidence/audit-cleanup-*.json`. No retention cleanup was run.
