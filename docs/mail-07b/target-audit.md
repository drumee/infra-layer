# Read-only target audit — 5 December 2026 (historical baseline)

The later owner upgrade and approved installation are recorded in
[activation-20261207.md](activation-20261207.md); retain these original baseline
facts as history rather than treating4GB as the current capacity.

Target explicitly confirmed by owner: `debian@oxymot.fr`, hostname
`vps-c5f4cd75`, public IPv4 `15.235.100.230`. Collection used SSH without agent
forwarding. Privileged commands were reads only. Initial unprivileged Docker
queries were refused; the retained follow-up uses existing passwordless sudo.
No container, user, directory, firewall rule or package was created on the VPS.

| Item | Observed state |
| --- | --- |
| OS | Debian13.8 (trixie), x86-64 |
| Docker / Compose |29.9.2 /5.6.1; containerd snapshotter, overlayfs, cgroup2 |
| CPU / RAM |2 vCPU;4,012,281,856 bytes RAM; no swap |
| Available RAM |2,277,232,640 bytes at first sample, not a reservation |
| Root storage | ext4; about26.45GiB available; Docker under `/var/lib/docker` |
| Public interface | ens3, IPv4/32, directly assigned; no upstream NAT indicated |
| IPv6 |2607:5300:205:200::d222/128 exists; mail IPv6 is not qualified |
| Host listeners |22,80,443; Ghost127.0.0.1:2368; form backend127.0.0.1:28971; DNS on loopback |
| Mail listeners | No25/465/587/993/1587/110/143/995 host listener |
| Host ingress | `inet oxymot_guard input`, policy drop; existing SSH source restriction and80/443 retained |
| Docker forwarding | iptables-nft Docker chains; IPv4 FORWARD drop with Docker-managed acceptance; control networks internal |
| Operator | Existing debian UID/GID1000; full sudo; not currently in docker group |
| TLS | Existing Let's Encrypt leaf only for oxymot.fr, expires9 January2027; does not cover mail-pilot.oxymot.fr |
| Issuer | Existing acme.sh and daily oxymot-acme-renew.timer; HTTP webroot, Let's Encrypt |
| Backup | Restic0.18 installed and daily blog backup service; pilot needs its own snapshot/export namespace |

## Existing services to preserve

Five active containers were observed: form application, its private SMTP relay
and signer, Ghost and MySQL. The form relay identifies as forms.oxymot.fr and
uses `[mail.drumee.com]:587`; it is not the proposed autonomous public mail service.
No existing application configuration or mail flow was exercised or switched.
Ghost and MySQL each have1GiB limits; the three form containers add1GiB limits.
Their total limits are3072MiB, with about1066MiB sampled use. A healthy installed
component is not retrospective evidence of a complete application mail workflow.

The site firewall persists through `/etc/oxymot-blog/nft/guard.nft`, whose first
statement destroys/recreates only its own table. Therefore a separately appended
mail rule needs a pilot service ordered after that guard; it cannot be assumed
to survive a later manual guard-file reload. The pilot guard must detect loss of
its owned grant and stop the pilot until reconciliation, leaving web/SSH intact.

## Compatibility disposition

MAIL-07AR exercised Docker29.9.3 with the **same containerd/overlayfs storage
family**, not Docker26. MAIL-06 also pinned a Docker29.9.2 private contract. No
full lab replay is justified by the observed patch difference. The final pilot
Compose JSON was passed over stdin to the target's `docker compose config
--quiet`: exit0, no daemon mutation or pull. Runtime/public behavior on29.9.2
remains an activation observation; syntax validation is not called a runtime pass.

The package's58 members match the qualified archive; the Debian closed inventory
pins it. The four Linux/amd64 image objects are present on testbox and exported
without rebuild. They are **not installed on the VPS**, so absence of their IDs
there is expected, not an image-integrity failure. No Docker daemon/storage-driver
switch, OS update, image rebuild or migration is proposed.

## Capacity gate

The unchanged mail limits total3520MiB. Existing limits3072MiB plus mail3520MiB
already exceed the current host RAM before the OS, backup helper and headroom.
These are ceilings rather than reservations, but idle RSS alone is insufficient
to admit an untrusted public service alongside existing production workloads.
This dossier requires **at least 8 GiB RAM** on the same target before activation,
with the provider's cost/restart implications reviewed by the owner. No resize,
reboot, swap creation or workload-limit reduction is authorized or executed here.
If that prerequisite is declined, choose another adequately sized target; do not
silently deploy the full profile onto the present4GB machine.

Reserve at least 8 GiB free disk for pilot loading/data/queue/backups and keep an
8GiB free-space stop floor. This is a conservative operational budget, not an
ext4 project quota. Monitor queue/disk growth and stop only the pilot before
shared-disk exhaustion. Existing applications and their provider remain intact.

Raw private evidence: `target-audit.json`, `target-delta.json`,
`target-followup.json`, `target-compose-final.json` in the new run on testbox.
Machine identity, key material, container environment and credentials are not
published. The audit did not read private TLS keys or application secret files.
