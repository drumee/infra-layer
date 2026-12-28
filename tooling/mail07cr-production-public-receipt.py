#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Export only allowlisted non-sensitive fields from actual R5B/R6 evidence."""
import json,os,pathlib
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);host=os.uname().nodename
def load(n):return json.loads((R/'evidence'/n).read_text())
if host=='oxymot-fr':
 assert str(R)=='/root/artifacts/infra-layer/MAIL-07C-R/production-execution-20261228-01'
 x=load('production-reception.json');p=load('preservation.json');a=load('qualified-apply.stdout');v={'scope':'actual production R5B and partial R6','host':host,'at':x['at'],'qualified_apply':a,'checks':{k:v for k,v in x['checks'].items() if not k.startswith('secret_source_')},'all_existing_secret_sources_unchanged':all(v for k,v in x['checks'].items() if k.startswith('secret_source_')),'sources':x['sources'],'queue_count':x['queue_count'],'production_reboot_observed':False,'historical_exports_verified':p['historical_exports_verified'],'preserved_file_count':len(p['preserved_files']),'wrapper_attributes_preserved':p['wrapper_bytes_and_attributes_verified'],'new_export':p['new_export'],'migration_recovery':load('migration-recovery-receipt.json')}
else:
 assert host=='testbox' and R==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/production-observer-20261228-01'
 before=load('preparation.json');after=load('post-migration.json');dns={n:sorted(x['answers'])==sorted(after['dns'][n]['answers']) for n,x in before['dns'].items()};assert all(dns.values());v={'scope':'external reception and actual isolated restore of new production ciphertext','host':host,'external':{k:after[k] for k in ['at','http','smtp','imaps','ptr','messages_sent','smtp_auth_attempts']},'dns_records_unchanged':dns,'backup_integrity_and_restore':load('production-backup-integrity-and-restore.json'),'migration_recovery_offhost':load('migration-recovery-offhost.json')}
v['timer_observations']=[json.loads(p.read_text()) for p in sorted((R/'evidence').glob('timer-observation-*.json'))];v['final_r6_closed']=False;v['pending_controls']=['T11 actual scheduled backup','T20 actual scheduled offhost copy'];out=R/'evidence/public-reception.json';out.write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'file':str(out),'scope':v['scope'],'final_r6_closed':False}))
