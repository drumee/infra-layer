# Effective dependencies and lock boundaries

Arrow `A → B` below means an ordering or explicitly labelled activation relationship, not responsibility transfer to an application.

```mermaid
flowchart TD
  docker[Docker] --> firewall[SMTP firewall unit]
  guard[Existing host nft guard] --> firewall
  firewall --> mail[infra-mail-pilot.service]
  mail -->|After| backup[SMTP backup service]
  mail -->|After| monitor[SMTP monitor service]
  bt[Daily persistent backup timer] -->|Triggers| backup
  mt[Monitor timer] -->|Triggers| monitor
  backup -->|OnFailure| alert[Mail backup journal alert]
  backup --> wrap[Export wrapper lock]
  wrap --> admin[Mail administrative lock]
  admin --> host[Professional host identity guard]
  host -->|Only if admitted| transport[Separate native transport lock]
  transport --> dsync[Dovecot selective backup]
  dsync --> seal[Configuration export and GPG sealing]
  monitor -->|Read-only health / age checks| ages[Snapshot and sealed-export age]
```

Common implicit systemd dependencies (`sysinit.target`, `system.slice`, basic targets, journal socket and required mounts) are preserved in the machine-readable evidence. The focused SMTP graph has no ordering cycle. Its base service requires Docker and the SMTP firewall; its firewall requires Docker and the existing nft guard. Neither timer nor operation depends on Oxy-form, Ghost or somanos.com.

The export wrapper lock is held across the whole run. The mail administrative and native transport locks are different files; they are not recursive acquisition of the wrapper lock. Administrative acquisition is bounded; native transport contention is nonblocking. TimeoutStartSec bounds the systemd backup at 600 seconds. The monitor has a 240-second service timeout and bounded subprocess calls, but no export/admin/transport lock.

On a critical mail-infrastructure condition, the historical monitor can fence/stop its own SMTP units. On a missing private client identity it can close its mail-owned application connector. This is provider endpoint protection, not an application restart or restore. No such condition was present in the observed monitor alerts, and none was induced.

The graph is a diagnosis of the observed units and scripts. It does not replace the isolated R6 concurrency and interruption tests or qualify every generic platform dependency.
