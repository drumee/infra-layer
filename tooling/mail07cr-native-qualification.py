#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Real legacy-v5 VM integration. Synthetic mail only; no production target accepted."""
import base64,datetime,hashlib,json,os,pathlib,signal,subprocess,sys,time,uuid
sys.dont_write_bytecode=True
CAP=pathlib.Path('/opt/mail07cr-src/capabilities/host-identity');sys.path.insert(0,str(CAP));import engine as E
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert R==pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');assert os.getuid()==0
assert pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
LAB=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');BASE=LAB/'work/native-identity';DEB=pathlib.Path('/home/lab/debian');PRODUCER=DEB/'profiles/mail';CFG=BASE/'config.json'
R.joinpath('evidence').mkdir(mode=0o700,exist_ok=True);R.joinpath('work').mkdir(mode=0o700,exist_ok=True)
REPORT=R/'evidence'/('native-'+sys.argv[1]+'-'+uuid.uuid4().hex+'.json');checks=[]
def save():E.record(REPORT,{'checks':checks,'at':datetime.datetime.now(datetime.timezone.utc).isoformat()})
def check(name,value,detail=None):
 checks.append({'name':name,'pass':bool(value),'detail':detail});save();print(('PASS ' if value else 'FAIL ')+name,flush=True)
 if not value:raise RuntimeError(name)
def run(args,ok=True,**kw):
 p=subprocess.run(list(map(str,args)),capture_output=True,timeout=600,**kw)
 if ok and p.returncode:
  E.atomic(R/'evidence'/('child-'+uuid.uuid4().hex+'.log'),p.stdout+p.stderr);raise RuntimeError('CHILD_FAILED '+str(args[:2]))
 return p
def lab(args,**kw):return run(['/usr/bin/setpriv','--reuid=1000','--regid=1000','--init-groups',*args],**kw)
def ctl(args,ok=True):return lab(['node',PRODUCER/'operator.js',*args,'--config',CFG,'--json'],ok=ok)
def profile():return E.decode(E.file_bytes('/etc/drumee-host-identity-lab.json'))
def state():return E.decode(E.file_bytes(R/'work/active-plan.json'))
def grant(p,action='apply',journal=None):
 # Automated grant issuance exists only in this lab script, not in the capsule.
 a={'contract':'drumee.host-identity-approval/1','approval_id':str(uuid.uuid4()),'action':action,'operation_id':p['operation_id'],'plan_sha256':E.digest(E.canonical(p)),'capsule_sha256':E.capsule_hash(),'binding_sha256':E.digest(E.canonical(p['binding'])),'from':p['from'],'to':p['to'],'not_before':int(time.time())-10,'expires_at':int(time.time())+86400,'journal_sha256':E.digest(E.canonical(journal)) if journal else None}
 f=R/'work'/('grant-'+a['approval_id']+'.json');E.atomic(f,E.canonical(a)+b'\n',mode=0o400);return f

def invoke(p,action,f):
 fd=os.open(f,os.O_RDONLY)
 try:return getattr(E.Migration(p),action)(fd,E.digest(f.read_bytes()))
 finally:os.close(fd)
def snapshot():
 p=json.loads((BASE/'professional-state.json').read_text())['project'];ids=run(['docker','ps','-aq','--filter','label=com.docker.compose.project='+p]).stdout.decode().split();values=json.loads(run(['docker','inspect',*ids]).stdout)
 c={x['Name']:{'id':x['Id'],'started':x['State']['StartedAt'],'image':x['Image']} for x in values}
 q=run(['docker','exec',p+'-postfix-1','postqueue','-c','/config','-j']).stdout
 prep=json.loads((BASE/'service/durable/operator-state/prepared.json').read_text());cfg=json.loads(CFG.read_text());files=[s['file'] for s in cfg['secret_sources']]+[str(BASE/'service/durable/registry/public/current.json')]
 return {'containers':c,'queue_sha256':E.digest(q),'files':{str(x):E.digest(pathlib.Path(x).read_bytes()) for x in files},'storage':prep['storage'],'revision':prep['revision'],'transport_digest':prep['transport_digest']}
def preflight():return E.System().preflight(profile(),str(uuid.uuid4()))
def refuse_preflight(expected):
 try:preflight()
 except E.Refusal as ex:check('legacy-guard-refusal-'+expected,ex.code==expected,ex.code);return
 check('legacy-guard-refused',False)
def backup(ok=True):
 rev=json.loads((BASE/'service/durable/operator-state/prepared.json').read_text())['revision']
 return ctl(['mail','backup-mailbox','contact@oxymot.fr','--if-revision',rev,'--request-id',str(uuid.uuid4()),'--execute'],ok=ok)
if sys.argv[1] in ['qualification','qualification-crash','reapply']:
 first=sys.argv[1]!='reapply'
 if first:
  statepath=pathlib.Path('/var/lib/drumee-host-identity-lab');statepath.mkdir(mode=0o700,exist_ok=True)
  p={'contract':'drumee.host-identity-profile/1','adapter':'mail-professional-v1','id':'mail-lab','configuration':str(CFG),'state':str(statepath),'producer':str(PRODUCER),'uid':1000,'gid':1000,'hostname_file':'/etc/hostname','hosts_file':'/etc/hosts','cloud_dropin':'/etc/cloud/cloud.cfg.d/99-drumee-host-identity.cfg'}
  E.atomic('/etc/drumee-host-identity-lab.json',E.canonical(p)+b'\n',mode=0o400);preflight();check('unchanged-v5-original-host-admitted',True)
  E.System().set_hostname('mail-renamed-qualification');refuse_preflight('MAIL_PROFESSIONAL_HOST_MISMATCH')
  x=backup(ok=False);check('native-backup-refuses-drift',x.returncode!=0 and json.loads(x.stdout)['code']=='MAIL_PROFESSIONAL_HOST_MISMATCH')
 else:
  p=profile()
 # First scenario includes real mid-write SIGKILL and full system rollback; second
 # starts at a deliberately already-renamed runtime, matching the incident shape.
 if first:E.System().set_hostname('mail-identity-qualification')
 else:E.System().set_hostname('mail-renamed-qualification')
 p=E.plan(profile(),'mail-renamed-qualification',str(uuid.uuid4()));E.record(R/'work/active-plan.json',p);f=grant(p);E.record(R/'work/active-grant.json',{'file':str(f)})
 before=snapshot();E.record(R/'work/before-migration.json',before)
 if first:
  pid=os.fork()
  if pid==0:
   E._phase_hook=lambda n:os.kill(os.getpid(),signal.SIGKILL) if n=='write:runtime-hostname' else None
   try:invoke(p,'apply',f)
   except BaseException:os._exit(3)
   os._exit(4)
  _,status=os.waitpid(pid,0);check('real-crash-between-hostname-and-metadata',os.WIFSIGNALED(status))
  refuse_preflight('MAIL_RECOVERY_REQUIRED')
  if sys.argv[1]=='qualification-crash':
   E.record(R/'work/pre-reboot-binding.json',E.System().binding(p['inputs']['root']));E.record(R/'work/crash-boot.json',{'boot_id':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip()});check('pending-transaction-retained-for-real-reboot',True);raise SystemExit(0)
  invoke(p,'reconcile',f)
 else:invoke(p,'apply',f)
 check('migration-completed',E.Migration(p)._journal()['phase']=='completed');preflight();check('unchanged-v5-successor-admitted',True)
 check('zero-container-restart-and-public-identity-change',snapshot()==before)
 check('static-and-transient-target',pathlib.Path('/etc/hostname').read_text().strip()==E.System().hostname()=='mail-renamed-qualification')
 check('original-receipt-preserved',E.digest(pathlib.Path(p['inputs']['receipt_path']).read_bytes())==p['inputs']['receipt_sha256'])
 E.record(R/'work/pre-reboot-binding.json',E.System().binding(p['inputs']['root']))
elif sys.argv[1]=='resume-after-reboot':
 p=state();refuse_preflight('MAIL_RECOVERY_REQUIRED');check('different-boot-after-critical-interruption',pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip()!=E.decode(E.file_bytes(R/'work/crash-boot.json'))['boot_id'])
 before=snapshot();f=pathlib.Path(E.decode(E.file_bytes(R/'work/active-grant.json'))['file']);invoke(p,'reconcile',f);preflight();check('real-reboot-gap-reconciled-under-unchanged-v5',True)
 check('resume-caused-zero-container-or-public-identity-change',snapshot()==before);E.Migration(p)._verify_files(E.Migration(p)._journal());check('all-managed-system-and-auth-files-consistent',True)
elif sys.argv[1]=='verify-rollback-reboot':
 p=state();m=E.Migration(p);m._verify_files(m._journal(),False);check('complete-rollback-survived-real-reboot',E.System().hostname()==p['initial_hostname']);preflight();check('original-v5-authorization-after-rollback-reboot',True)
elif sys.argv[1]=='seed-queue':
 fixture=json.loads((BASE/'professional-state.json').read_text());project=fixture['project'];tag='host-identity-queue-'+uuid.uuid4().hex;E.record(R/'work/queue-fixture.json',{'tag':tag})
 E.atomic(BASE/'control/mode',b'defer',1000,1000)
 lab(['docker','run','--rm','--network',project+'-edge','--ip','10.246.57.10','--user','1000:1000','--mount','type=bind,source='+fixture['harness']+',target=/lab,readonly','--mount','type=bind,source='+str(BASE/'keys')+',target=/keys,readonly','--mount','type=bind,source='+str(BASE/'control')+',target=/control','--entrypoint','python3','sha256:e5825aad42bc58632a89ec7950adbe76f1f658ac301b173ca7bbbf198c96078b','/lab/client.py','send','ghost','contact@oxymot.fr','sink@dest.invalid',tag,'587'])
 for _ in range(60):
  rows=[json.loads(line) for line in run(['docker','exec',project+'-postfix-1','postqueue','-c','/config','-j']).stdout.splitlines()]
  if len(rows)==1 and rows[0]['queue_name']=='deferred':break
  time.sleep(.5)
 check('real-controlled-deferred-message-before-migration',len(rows)==1 and rows[0]['queue_name']=='deferred');E.record(R/'work/queue-before.json',rows)
elif sys.argv[1]=='drain-queue':
 project=json.loads((BASE/'professional-state.json').read_text())['project'];E.atomic(BASE/'control/mode',b'accept',1000,1000);run(['docker','exec',project+'-postfix-1','postqueue','-c','/config','-f'])
 for _ in range(80):
  rows=run(['docker','exec',project+'-postfix-1','postqueue','-c','/config','-j']).stdout
  if not rows.strip():break
  time.sleep(.5)
 check('preserved-controlled-queue-drains-after-independent-receiver-recovery',not rows.strip());tag=E.decode(E.file_bytes(R/'work/queue-fixture.json'))['tag'].encode();copies=sum(tag in f.read_bytes() for f in (BASE/'witness').glob('message-*.eml'));check('accepted-controlled-message-delivered-exactly-once',copies==1)
elif sys.argv[1]=='cli-negatives':
 import shlex
 p=state();m=E.Migration(p);original=m._journal();f=pathlib.Path(E.decode(E.file_bytes(R/'work/active-grant.json'))['file']);h=E.digest(f.read_bytes());args=['/usr/bin/python3','-I','-B',str(CAP/'cli.py'),'apply','--plan',str(R/'work/active-plan.json'),'--approval-file',str(f),'--approval-sha256',h]
 # A mount/UTS namespace supplies an unauthorized machine-id to the real binding
 # reader. No machine-id, hostname, mount or service in the parent VM is changed.
 foreign=R/'work/foreign-machine-id';E.atomic(foreign,('f'*32+'\n').encode(),mode=0o400);binding=E.System().binding(p['inputs']['root']);command='/usr/bin/mount --bind '+shlex.quote(str(foreign))+' /etc/machine-id && '+shlex.join(args)
 z=run(['/usr/bin/unshare','--mount','--uts','--propagation','private','/bin/sh','-c',command],ok=False);check('real-binding-reader-rejects-foreign-machine-with-same-name',z.returncode!=0 and json.loads(z.stdout)['code']=='HOST_IDENTITY_MACHINE_MISMATCH');check('namespace-negative-left-parent-machine-unchanged',binding==E.System().binding(p['inputs']['root']))
 z=run(args,ok=False);check('actual-cli-refuses-consumed-apply',z.returncode!=0 and json.loads(z.stdout)['code']=='HOST_IDENTITY_APPROVAL_CONSUMED')
 bad=R/'work/tampered-grant.json';E.atomic(bad,f.read_bytes()+b' ',mode=0o400);badargs=args.copy();badargs[badargs.index('--approval-file')+1]=str(bad);z=run(badargs,ok=False);check('actual-cli-refuses-altered-descriptor',z.returncode!=0 and json.loads(z.stdout)['code']=='HOST_IDENTITY_AUTHORITY_TAMPERED');check('negative-tests-left-operation-journal-unchanged',m._journal()==original)
elif sys.argv[1]=='events-proof':
 before=snapshot();start=datetime.datetime.now(datetime.timezone.utc).isoformat();p=E.plan(profile(),'mail-alternate-qualification',str(uuid.uuid4()));f=grant(p);invoke(p,'apply',f);preflight();m=E.Migration(p);rollback_grant=grant(p,'rollback',m._journal());invoke(p,'rollback',rollback_grant);end=datetime.datetime.now(datetime.timezone.utc).isoformat();check('second-independent-name-migration-and-rollback',snapshot()==before)
 project=json.loads((BASE/'professional-state.json').read_text())['project'];z=run(['docker','events','--since',start,'--until',end,'--filter','type=container','--filter','label=com.docker.compose.project='+project,'--format','{{json .}}']);E.atomic(R/'evidence/docker-identity-window.jsonl',z.stdout);rows=[json.loads(line) for line in z.stdout.splitlines()];forbidden={'create','start','restart','die','destroy','kill','update','pause','unpause'};actions=[v.get('Action') or v.get('status') for v in rows];check('actual-docker-events-no-provider-lifecycle-action',not forbidden.intersection(actions),{'events':len(rows),'actions':sorted(set(actions))})
elif sys.argv[1]=='fixture-renew-and-rearm':
 # The legacy fixture generated a two-day leaf. Preserve its renewal alert, then
 # renew only this synthetic leaf through the unchanged native TLS maintenance API.
 E.atomic(R/'evidence/monitor-pre-renewal.log',run(['journalctl','-u','infra-mail-pilot-monitor.service','--no-pager','-o','cat']).stdout)
 leaf=BASE/'keys/fixture-renewed.pem';lab(['openssl','x509','-req','-in',BASE/'keys/mail.csr','-CA',BASE/'keys/ca.pem','-CAkey',BASE/'keys/ca.key','-set_serial','2026122801','-days','60','-extfile',BASE/'keys/mail.ext','-out',leaf]);leaf.chmod(0o600)
 before=snapshot();rev=json.loads((BASE/'service/durable/operator-state/prepared.json').read_text())['revision'];z=ctl(['mail','tls','rotate','mail.oxymot.fr','--certificate-file',str(leaf),'--key-file',str(BASE/'keys/key.pem'),'--ca-file',str(BASE/'keys/ca.pem'),'--if-revision',rev,'--request-id',str(uuid.uuid4()),'--execute']);check('legacy-tls-maintenance-consumes-successor-authorization',json.loads(z.stdout)['data']['changed'])
 after=snapshot();check('separate-fixture-tls-renewal-keeps-containers',before['containers']==after['containers'])
 E.record(R/'work/timer-expected.json',{'armed_monotonic_us':int(time.monotonic()*1000000)});run(['systemctl','restart','infra-mail-pilot-backup.timer','infra-mail-pilot-monitor.timer']);check('independent-lab-timers-rearmed-with-fresh-observation-gate',True)
elif sys.argv[1]=='boot-unit':
 prepared=json.loads((BASE/'service/durable/operator-state/prepared.json').read_text());project=prepared['project']
 text='[Unit]\nAfter=docker.service\nRequires=docker.service\n[Service]\nType=oneshot\nUser=lab\nSupplementaryGroups=docker\nRemainAfterExit=yes\nExecStart=/usr/bin/docker compose -p '+project+' -f '+prepared['compose_file']+' up -d --no-recreate --pull never\n[Install]\nWantedBy=multi-user.target\n'
 E.atomic('/etc/systemd/system/infra-mail-pilot.service',text.encode(),mode=0o644);run(['systemd-analyze','verify','/etc/systemd/system/infra-mail-pilot.service']);run(['systemctl','daemon-reload']);run(['systemctl','enable','--now','infra-mail-pilot.service']);check('isolated-independent-provider-boot-unit-enabled',True)
elif sys.argv[1]=='post-reboot':
 p=state();preflight();check('v5-preflight-after-real-reboot',True)
 check('hostname-persisted-after-cloud-init',E.System().hostname()==pathlib.Path('/etc/hostname').read_text().strip()=='mail-renamed-qualification')
 check('stable-machine-binding-after-reboot',E.System().binding(p['inputs']['root'])==E.decode(E.file_bytes(R/'work/pre-reboot-binding.json')))
 cloud=run(['python3','-c','from cloudinit import util;from cloudinit.stages import Init;i=Init();i.read_cfg();print(i.cfg.get("preserve_hostname"))']).stdout.decode().strip()
 check('cloud-init-preserve-hostname-effective',cloud=='True')
 check('local-resolution-target',run(['getent','hosts','mail-renamed-qualification'],ok=False).returncode==0)
 check('native-backup-after-reboot',json.loads(backup().stdout)['data']['complete'])
 f=pathlib.Path(E.decode(E.file_bytes(R/'work/active-grant.json'))['file']);z=run(['/usr/bin/python3','-I','-B',CAP/'cli.py','reconcile','--plan',R/'work/active-plan.json','--approval-file',f,'--approval-sha256',E.digest(f.read_bytes())]);check('packaged-cli-idempotent-reconcile-after-reboot',json.loads(z.stdout)['phase']=='completed')
elif sys.argv[1]=='rollback':
 p=state();before=snapshot();m=E.Migration(p);f=grant(p,'rollback',m._journal());result=invoke(p,'rollback',f);check('rollback-completed',result['phase']=='rolled-back');m._verify_files(m._journal(),False)
 check('system-files-and-original-authorization-restored',True);check('runtime-hostname-restored',E.System().hostname()==p['initial_hostname']);check('rollback-zero-container-or-public-identity-change',snapshot()==before);preflight();check('original-v5-authorization-works-after-full-rollback',True)
else:raise RuntimeError('UNSUPPORTED_LAB_ACTION')
