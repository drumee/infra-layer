# OX-LC-01 conformity assessment

The controlling rule is the owner's explicit instruction: a dependency is a consumption contract, not transfer of the provider's lifecycle responsibility. The numbered mapping below follows the ten requirements in this task. The independently numbered original specification has not yet been located; do not silently substitute this mapping for that document.

| Requirement | Standalone SMTP diagnosis / proposed provider-owned identity migration | Wider application platform limitation |
|---|---|---|
| LC-01 Independent provider lifecycle | Own units, timers and backup path; migration is a provider-owned, authorization-only transaction with separately approved hostname persistence | No platform-wide conformity claim |
| LC-02 Monitoring does not operate application lifecycle | No consumer backup/restore/restart/image change; conditional closure concerns mail-owned endpoints | Endpoint ownership must remain explicit |
| LC-03 Provider backup independent of consumers | No application readiness or lifecycle call; optional Oxy-form integration metadata is skipped when absent | Review the optional cross-owner metadata capture separately |
| LC-04 Consumer cannot trigger provider backup | No such call in the examined standalone paths; future Ghost must receive only SMTP consumption credentials | Global consumer compositions are not proven to enforce this invariant everywhere |
| LC-05 No backup/monitor dependency cycle | No focused systemd ordering cycle or recursive script call found | Not a proof about all platform units |
| LC-06 No lock deadlock | Different wrapper/admin/transport locks, no observed reverse order; current failure precedes transport locking | Contention/interruptions require isolated R6 tests |
| LC-07 Application rollback does not restore SMTP | Proposed action invokes no application rollback or SMTP restore | Generic application rollback is still blocked/unqualified in the examined references |
| LC-08 Scoped VERIFIED_BACKUP_REQUIRED | Not invoked by this provider backup path or host-identity migration | Historical application image-change scope is the separate OX-LC-01 defect; guards must not be bypassed |
| LC-09 Consumer outage does not block provider maintenance | No consumer unit dependency; optional metadata absence is tolerated | Prove unavailable-consumer cases in the isolated qualification |
| LC-10 SMTP outage does not block an independent app operation | Proposed repair introduces no application dependency or shared lifecycle call | Positive application-only transition remains a proposed witness in OX-05A, not a qualified global correction |

A future Ghost attachment must remain an SMTP client relationship with its own identity and From grants. Ghost must not trigger SMTP backup, restore, restart or image replacement; SMTP maintenance must not require Ghost. This lot creates no Ghost account, Somanos key or inter-VPS network.

## Isolated implementation qualification

The delivered [candidate reception](MAIL-07C-R-Host-Identity-Migration-Qualification.md) adds evidence to this task-based mapping without claiming global platform correction:

| Task invariant | Candidate result |
|---|---|
| LC-01 | Independent one-shot coordinator and provider-owned state; no application lifecycle entrypoint |
| LC-02 | Migration invokes no monitoring/application lifecycle action; normal and alerting provider supervision tested separately |
| LC-03 | Native encrypted backup and selective restoration succeed with no consumer application installed |
| LC-04 | No consumer-triggered provider backup API is introduced; production Ghost credentials/network remain absent |
| LC-05 | Existing graph unchanged; no recursive operation or new systemd application/provider edge |
| LC-06 | Competing-process/native-lock refusals and 40 systematic interruption boundaries pass; same-operation recovery is bounded |
| LC-07 | Full metadata/system rollback causes no provider recreation/restart/data restore; Docker event window confirms this |
| LC-08 | Recovery snapshot contains the operation's own metadata/system settings; no global VERIFIED_BACKUP_REQUIRED invocation |
| LC-09 | No Oxy-form/Ghost readiness requirement; real provider maintenance succeeds independently |
| LC-10 | No application operation or new support lifecycle dependency is introduced; wider platform positive transitions remain out of scope |

Provider backup/restore/TLS maintenance/timer tests are separate from the migration transaction. No generic Ox-OS migration, unestablished source redistribution, DNS/MX/PTR change or production modification is included.
