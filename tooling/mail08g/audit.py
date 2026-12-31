#!/usr/bin/env python3
"""Read-only production inventory. stdout is expurgated; no service/DB/config writes."""
import ast,collections,datetime,hashlib,json,os,pathlib,re,sqlite3,stat,subprocess
assert os.geteuid()==0 and os.uname().nodename=='oxymot-fr'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return pathlib.Path(p).read_bytes()
def command(args):
 p=subprocess.run(list(map(str,args)),capture_output=True,timeout=60)
 return {'exit':p.returncode,'out':p.stdout.decode(errors='replace').strip()}
def properties(unit):
 fields=['Id','ActiveState','SubState','Result','ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','LastTriggerUSec','NextElapseUSecRealtime','FragmentPath','DropInPaths','After','Before','Requires','Wants','BindsTo','PartOf','OnFailure','User','Group']
 p=command(['systemctl','show',unit,*['--property='+v for v in fields]]);return dict(x.split('=',1) for x in p['out'].splitlines() if '=' in x)
def metadata(p):
 p=pathlib.Path(p);s=p.lstat();return dict(path=str(p),uid=s.st_uid,gid=s.st_gid,mode=oct(stat.S_IMODE(s.st_mode)),symlink=p.is_symlink(),links=s.st_nlink,bytes=s.st_size)
cfgfile=pathlib.Path('/srv/infra-mail-pilot/config.json');cfg=json.loads(read(cfgfile));service=cfg['service'];root=pathlib.Path(service['deployment']['root']);P=pathlib.Path('/opt/infra-mail-pilot/debian');profile=P/'profiles/mail';op=root/'durable/operator-state';prepared=json.loads(read(op/'prepared.json'));ref=cfg['professional_activation'];approval=json.loads(read(ref['file']))
v={'scope':'MAIL-08G1 read-only; no native preflight/monitor/operator mutator','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':'oxymot-fr','production_modified':False,'checks':{}}
v['system']={'os_release':pathlib.Path('/etc/os-release').read_text(),'kernel':os.uname().release,'cpu_count':os.cpu_count(),'load':os.getloadavg(),'uptime_seconds':float(pathlib.Path('/proc/uptime').read_text().split()[0]),'memory_kib':{line.split(':')[0]:int(line.split()[1]) for line in pathlib.Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:','MemAvailable:','SwapFree:','SwapTotal:'))},'versions':{name:command(args) for name,args in {'node':['node','--version'],'docker':['docker','version','--format','{{.Server.Version}}'],'compose':['docker','compose','version'],'nginx':['nginx','-v'],'wg':['wg','--version']}.items()}}
v['filesystems']={}
for path in [root,root.parent,pathlib.Path('/opt/infra-mail-pilot'),pathlib.Path('/srv/infra-mail-pilot-backups')]:
 s=os.statvfs(path);v['filesystems'][str(path)]={'free_bytes':s.f_bavail*s.f_frsize,'free_inodes':s.f_favail,'mount':json.loads(command(['findmnt','-J','-T',path,'-o','TARGET,FSTYPE,OPTIONS,SOURCE'])['out'])}
v['host_identity']={'static':command(['hostnamectl','--static'])['out'],'transient':command(['hostnamectl','--transient'])['out'],'nss':command(['getent','hosts','oxymot-fr']),'cloud_preserve_hostname':command(['cloud-init','query','merged_cfg.preserve_hostname']),'approval':metadata(ref['file']),'approval_sha256':sha(read(ref['file'])),'approved_hostname':approval['target_hostname'],'machine_id_matches':pathlib.Path('/etc/machine-id').read_text().strip()==approval['machine_id'],'docker_version_matches':v['system']['versions']['docker']['out']==approval['docker_version'],'root_device_inode_match':(root.stat().st_dev,root.stat().st_ino)==(approval['root_dev'],approval['root_ino']),'prepared_approval_matches':prepared.get('professional_activation')==approval,'config_approval_digest_matches':sha(read(ref['file']))==ref['sha256']}
v['checks']['authorized_current_host']=all(v['host_identity'][k] for k in ['machine_id_matches','docker_version_matches','root_device_inode_match','prepared_approval_matches','config_approval_digest_matches']) and approval['target_hostname']=='oxymot-fr'
v['transport']={'config_sha256':sha(read(cfgfile)),'runtime_revision':prepared['revision'],'transport_digest':prepared['transport_digest'],'project':prepared['project'],'owner_uid':service['deployment']['owner_uid'],'owner_gid':service['deployment']['owner_gid'],'hostname':service['hostname'],'receiving_domains':service['domains'],'sender_domains':service.get('sender_domains',[]),'filtering_enabled':'filtering' in service,'roles':list(prepared['compose']['services']),'images':{k:x['image'] for k,x in prepared['compose']['services'].items()},'root_metadata':metadata(root),'storage':prepared['storage'],'backup_storage':prepared.get('backup_storage'),'private_submission':service['networks']['private_submission'],'dkim':service['dkim']}
v['secret_files']=[dict(ref=s['ref'],**metadata(s['file'])) for s in cfg['secret_sources']]
certificate=next(s['file'] for s in cfg['secret_sources'] if s['ref']==service['tls']['certificate_ref']);ca=next(s['file'] for s in cfg['secret_sources'] if s['ref']==service['tls']['client_ca_ref'])
v['certificate']={'details':command(['openssl','x509','-in',certificate,'-noout','-subject','-issuer','-dates','-fingerprint','-sha256','-ext','subjectAltName']),'trust':command(['openssl','verify','-purpose','sslserver','-verify_hostname',service['hostname'],'-CAfile',ca,certificate])}
lock=json.loads(read(profile/'infra-source-lock.json'));sdk=profile/'.cache/consumer/node_modules/@drumee/infra-layer';bad=[];observed=set()
for p in sdk.rglob('*'):
 if p.is_file():observed.add(str(p.relative_to(sdk)))
 if p.is_symlink():bad.append(str(p.relative_to(sdk))+':symlink')
for name,digest in lock['files'].items():
 p=sdk/name
 if not p.is_file() or sha(read(p))!=digest or p.stat().st_nlink!=1 or p.stat().st_mode&0o022 or p.stat().st_uid!=service['deployment']['owner_uid']:bad.append(name)
v['sdk']={'receipt_sha256':sha(read(profile/'infra-source-lock.json')),'source':lock.get('revision'),'archive_sha256':lock.get('sha256'),'package_version':json.loads(read(sdk/'package.json'))['version'],'members':len(lock['files']),'bad':bad,'inventory_exact':observed==set(lock['files'])}
v['checks']['old_sdk_exact_58']=len(lock['files'])==58 and not bad and observed==set(lock['files'])
v['program']={'path':str(P),'path_metadata':metadata(P),'resolved':str(P.resolve()),'files':{str(p.relative_to(P)):sha(read(p)) for p in (profile/'admin').iterdir() if p.is_file() and p.suffix in ('.py','.cjs','.json')}}
for name in ['operator.js','consumer.cjs','lifecycle.cjs','create-mailbox','professional-activation.cjs','private-activation.cjs','infra-source-lock.json']:
 if (profile/name).is_file():v['program']['files']['profiles/mail/'+name]=sha(read(profile/name))
dbfile=op/'admin/registry.sqlite3';assert dbfile.is_file();db=sqlite3.connect(dbfile.as_uri()+'?mode=ro',uri=True);db.execute('PRAGMA query_only=ON')
meta={k:json.loads(x) for k,x in db.execute('SELECT key,value FROM meta')};pending=[{'id':i,'phase':p} for i,p in db.execute("SELECT id,phase FROM operations WHERE phase NOT IN ('applied','aborted')")];state=meta['applied_state']
v['administration']={'schema_version':db.execute('PRAGMA user_version').fetchone()[0],'integrity':db.execute('PRAGMA integrity_check').fetchall()==[('ok',)],'desired_revision':meta['desired_revision'],'applied_revision':meta['applied_revision'],'desired_applied_state_equal':meta['desired_state']==state,'pending':pending,'database':metadata(dbfile),'database_inode':dbfile.stat().st_ino,'mailboxes':len(state['mailboxes']),'mailbox_live':sum(not x.get('deleted') for x in state['mailboxes']),'aliases':len(state['aliases']),'account_ids':[{'id':x['id'],'enabled':x['enabled'],'deleted':x['deleted'],'sender_only':x.get('sender_only',False),'submission_limits':x.get('submission_limits')} for x in state['accounts']],'native_generation':json.loads(read(root/'durable/registry/public/current.json'))['generation'],'protected_identity_digest':sha(json.dumps({k:state[k] for k in ['mailboxes','aliases','accounts']},sort_keys=True,separators=(',',':')).encode()),'operations':db.execute('SELECT count(*) FROM operations').fetchone()[0]};db.close()
v['checks']['authority_coherent']=v['administration']['integrity'] and not pending and meta['desired_revision']==meta['applied_revision']==v['administration']['native_generation'] and meta['desired_state']==state
v['barriers']={name:(json.loads(read(op/name)).get('phase') if (op/name).suffix=='.json' else True) for name in ['professional-maintenance-pending','domain-transition.json','outbound-transition.json','tls-intent.json','quota-drain.json'] if (op/name).exists()};v['barriers']['admission_closed']=(root/'durable/registry/public/admission-closed').exists();v['barriers']['recovery_fence']=json.loads(read(root/'recovery-fence.json'))['phase'] if (root/'recovery-fence.json').exists() else None
ids=command(['docker','ps','-aq'])['out'].split();containers=json.loads(command(['docker','inspect',*ids])['out'])
v['containers']=[{'name':c['Name'],'id':c['Id'],'image':c['Image'],'project':c['Config'].get('Labels',{}).get('com.docker.compose.project'),'running':c['State']['Running'],'paused':c['State']['Paused'],'oom':c['State']['OOMKilled'],'health':c['State'].get('Health',{}).get('Status'),'started':c['State']['StartedAt'],'ports':c['HostConfig']['PortBindings']} for c in containers]
queue=command(['docker','exec',prepared['project']+'-postfix-1','postqueue','-c','/config','-j']);assert queue['exit']==0;rows=[json.loads(line) for line in queue['out'].splitlines()];v['queue']={'count':len(rows),'types':dict(collections.Counter(x['queue_name'] for x in rows)),'sha256':sha(queue['out'].encode())}
names=command(['systemctl','list-unit-files','--no-legend','--no-pager'])['out'].splitlines();units=sorted({line.split()[0] for line in names if re.search(r'(infra-mail|mail-production|infra-vpn)',line) and line.split()[0].endswith(('.service','.timer'))})
v['units']={name:properties(name) for name in units};v['unit_file_hashes']={}
for unit,info in v['units'].items():
 path=info.get('FragmentPath')
 if path and pathlib.Path(path).is_file():v['unit_file_hashes'][path]=sha(read(path))
 for path in info.get('DropInPaths','').split():
  if pathlib.Path(path).is_file():v['unit_file_hashes'][path]=sha(read(path))
v['operations_entrypoints']={}
for p in pathlib.Path('/usr/local/sbin').glob('*'):
 if any(t in p.name for t in ['infra-mail','mail-production','infra-vpn','create-mailbox']):
  if p.is_file():
   b=read(p);paths=sorted(set(re.findall(r'/((?:opt|srv|etc|usr)/[a-zA-Z0-9_./-]+)',b.decode(errors='replace'))));v['operations_entrypoints'][str(p)]={'metadata':metadata(p),'sha256':sha(b),'source_paths':['/'+x for x in paths],'references_checkpoint':b'checkpoint.py' in b,'references_selective':b'backupMailMailbox' in b or b'backup-mailbox' in b,'mentions_sqlite':b'sqlite' in b.lower(),'mentions_sdk_root':b'/opt/infra-mail-pilot/debian' in b}
v['failed_units']=command(['systemctl','--failed','--plain','--no-pager'])['out'];v['network']={'addresses':json.loads(command(['ip','-j','address'])['out']),'default_routes':json.loads(command(['ip','-j','route','show','default'])['out']),'rules':json.loads(command(['ip','-j','rule'])['out']),'wg':command(['wg','show','wg-infra']),'firewall_sha256':sha(command(['nft','list','ruleset'])['out'].encode())}
exports=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports');v['exports']={}
for name in ['latest.json']:
 if (exports/name).is_file():v['exports'][name]=json.loads(read(exports/name))
v['historical_exports']={'ciphertext_count':len(list(exports.glob('*.gpg'))),'complete_manifests':len([p for p in exports.iterdir() if p.is_dir() and (p/'manifest.json').exists()])}
v['recent_journals']={}
for unit in units:
 if not unit.endswith('.service'):continue
 p=command(['journalctl','-u',unit,'--since','2026-12-30','--no-pager','-o','json','--output-fields=__REALTIME_TIMESTAMP,_SYSTEMD_INVOCATION_ID,MESSAGE']);events=[]
 for line in p['out'].splitlines():
  try:x=json.loads(line)
  except ValueError:continue
  message=x.get('MESSAGE','');item={'us':x.get('__REALTIME_TIMESTAMP'),'invocation':x.get('_SYSTEMD_INVOCATION_ID')}
  if message.startswith('{'):
   try:
    value=json.loads(message);item['result']={k:value[k] for k in ['critical','warnings','pilot_only_stop','mailboxes','bytes','sha256','file','at'] if k in value}
   except ValueError:continue
  elif any(term in message for term in ['Starting ','Finished ','Failed ','Deactivated successfully','status=']):item['systemd_event']=message
  else:continue
  events.append(item)
 v['recent_journals'][unit]=events[-16:]
print(json.dumps(v,indent=2))
