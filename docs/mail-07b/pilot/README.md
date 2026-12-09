# Installed pilot operations files

These are the scripts and units deployed for the approved pilot on vps-c5f4cd75;
they add no MTA, IMAP, filtering or cryptographic implementation. They call the
existing guarded Debian mail profile, native dsync/OpenSSL, Docker and nftables.
Actual root-owned target file hashes are in [deployed-candidate.json](../deployed-candidate.json).
Configuration/secrets and the host-bound approval receipt are excluded from Git.

| Source | Installed path / function |
| --- | --- |
|tls-deploy.py | /usr/local/sbin/infra-mail-pilot-tls-deploy; public-chain validation, immutable TLS generation, guarded rotation |
|firewall-control.py | /usr/local/sbin/infra-mail-pilot-firewall; atomic owned rules and fail-closed stop |
|firewall.nft | /etc/infra-mail-pilot/firewall.nft; target IPv4 host/forward fence |
|monitor.py | /usr/local/sbin/infra-mail-pilot-monitor; bounded startup grace, health/resources/TLS/backup age |
|backup.py | /usr/local/sbin/infra-mail-pilot-backup; coherent native snapshot and atomic completed export |
|infra-mail-pilot.service | Qualified generated guarded boot unit, bound to pilot firewall |
|other service/timer files | Matching /etc/systemd/system names; daily backup at02:15 Europe/Paris |

Do not execute these outside the approved hostname/configuration and scoped install
procedure. Keep installed scripts root-owned and non-writable by other users. The
operator remains the existing privileged debian account. The firewall controller
never flushes Docker/global rules; it rejects a foreign table or changed host
guard contract. Stop retains a deny fence while mail containers may still exist.

Containers retain restart=no; a guard failure does not trigger a restart loop.
The monitor allows health convergence only for120s after native start. Paused,
stopped and OOM-killed states are not masked. Native filtering/auth/rate/security
policies remain those of the qualified immutable payload.

The local backup timer does not perform off-host pull. Copy completed archives
and receipts through an already trusted SSH path, verify and retain them privately;
never disable host-key checking or purge the live spool/Maildir to recover space.
The first off-host snapshot was verified and pinned on testbox. No existing backup
job, provider service, main MX or other application is changed by these hooks.
