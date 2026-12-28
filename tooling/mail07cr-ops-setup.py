#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Install isolated operational fixtures, exact patch plus explicit layout adapters."""
import hashlib,json,os,pathlib,subprocess,sys,time,uuid
sys.dont_write_bytecode=True;sys.path.insert(0,'/opt/mail07cr-src/capabilities/host-identity');import engine as E
assert os.getuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
R=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');L=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01');BASE=L/'work/native-identity';DEB=pathlib.Path('/home/lab/debian');BACK=BASE/'service-backups';project=json.loads((BASE/'professional-state.json').read_text())['project'];original=pathlib.Path('/home/lab/backup.original.py')
def run(a,**kw):return subprocess.run(list(map(str,a)),capture_output=True,check=True,timeout=300,**kw)
def lab(a,**kw):return run(['/usr/bin/setpriv','--reuid=1000','--regid=1000','--init-groups',*a],**kw)
def file(p,b,mode=0o644,uid=0):E.atomic(p,b if isinstance(b,bytes) else b.encode(),uid,uid,mode)
# The production patch is built and checked before any lab-only adaptation.
patched=R/'work/backup.patched.py'
if not patched.exists():run(['python3','-I','-B','/opt/mail07cr-src/tooling/mail07cr-patch-backup.py',original,patched])
assert hashlib.sha256(patched.read_bytes()).hexdigest()=='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
run(['python3','-I','-B','/opt/mail07cr-src/tooling/mail07cr-error-proposal-test.py',patched])
secret=L/'work/gnupg-test-secret';public=BACK/'gnupg-public';secret.mkdir(mode=0o700,exist_ok=True);os.chown(secret,1000,1000);public.mkdir(mode=0o700,exist_ok=True);os.chown(public,1000,1000)
if not list((secret/'private-keys-v1.d').glob('*.key')):lab(['gpg','--homedir',secret,'--batch','--pinentry-mode','loopback','--passphrase','','--quick-generate-key','Isolated backup fixture <backup@fixture.invalid>','rsa2048','cert,sign','1d'])
keys=lab(['gpg','--homedir',secret,'--batch','--with-colons','--list-keys']).stdout.decode().splitlines();fpr=next(line.split(':')[9] for line in keys if line.startswith('fpr:'))
if len(list((secret/'private-keys-v1.d').glob('*.key')))<2:lab(['gpg','--homedir',secret,'--batch','--pinentry-mode','loopback','--passphrase','','--quick-add-key',fpr,'rsa2048','encr','1d'])
pub=lab(['gpg','--homedir',secret,'--batch','--export',fpr]).stdout;lab(['gpg','--homedir',public,'--batch','--import'],input=pub)
text=patched.read_text().replace("pathlib.Path('/srv/infra-mail-pilot')",'pathlib.Path('+repr(str(BASE))+')').replace("pathlib.Path('/srv/infra-mail-pilot-backups')",'pathlib.Path('+repr(str(BACK))+')').replace('/opt/infra-mail-pilot/debian',str(DEB)).replace('selective-infra-mail-pilot','selective-'+project).replace('CF777E3628BC12F55FC92EB7133B9622DE159C08',fpr)
# Existing reference export includes a service-specific source inventory. Keep it,
# backed by real isolated units and configuration, with no consumer installed.
(BASE/'secrets').mkdir(mode=0o700,exist_ok=True);os.chown(BASE/'secrets',1000,1000);file(BASE/'secrets/verifiers.json',(BASE/'verifiers.json').read_bytes(),0o600,1000)
file('/usr/local/sbin/infra-mail-pilot-backup',text,0o755)
file('/usr/local/sbin/infra-mail-pilot-tls-deploy','#!/bin/sh\n# Isolated fixture: no certificate replacement in this qualification.\nexit 0\n',0o755)
service='''[Unit]
Description=MAIL07CR isolated native SMTP fixture
After=docker.service
Requires=docker.service
[Service]
Type=oneshot
User=lab
SupplementaryGroups=docker
RemainAfterExit=yes
ExecStart=/usr/bin/docker compose -p PROJECT -f COMPOSE up -d --no-recreate --pull never
[Install]
WantedBy=multi-user.target
'''.replace('PROJECT',project).replace('COMPOSE',str(BASE/'compose.json'))
file('/etc/systemd/system/infra-mail-pilot.service',service)
fence='''#!/usr/bin/python3
import json,subprocess
names=NAMES
for n in names:assert json.loads(subprocess.check_output(['docker','network','inspect',n]))[0]['Internal']
'''.replace('NAMES',repr([project+'-edge',project+'-control']))
file('/usr/local/sbin/mail07cr-fence-check',fence,0o755)
file('/etc/systemd/system/infra-mail-pilot-firewall.service','[Service]\nType=oneshot\nRemainAfterExit=yes\nExecStart=/usr/local/sbin/mail07cr-fence-check\n')
monitor=pathlib.Path('/home/lab/monitor.original.py').read_text().replace('/srv/infra-mail-pilot-backups',str(BACK)).replace('/srv/infra-mail-pilot',str(BASE)).replace('selective-infra-mail-pilot','selective-'+project).replace("['infra-mail-pilot-'+x+'-1'","['"+project+"-'+x+'-1'")
a=monitor.index("f=call(['nft'");b=monitor.index("roles=",a)
monitor=monitor[:a]+"f=call(['/usr/local/sbin/mail07cr-fence-check']);g=f\nif f.returncode:critical.append('FIREWALL_FENCE_MISSING')\n"+monitor[b:]
file('/usr/local/sbin/infra-mail-pilot-monitor',monitor,0o755)
for name,cmd,user in [('backup','/usr/local/sbin/infra-mail-pilot-backup','lab'),('monitor','/usr/local/sbin/infra-mail-pilot-monitor','root')]:
 file('/etc/systemd/system/infra-mail-pilot-'+name+'.service','[Unit]\nAfter=infra-mail-pilot.service\nOnFailure=mail07cr-alert.service\n[Service]\nType=oneshot\nUser='+user+'\nSupplementaryGroups=docker\nEnvironment=HOME='+('/home/lab' if user=='lab' else '/root')+'\nExecStart='+cmd+'\nTimeoutStartSec=600\n')
 # Real timer trigger, independently owned; production calendars are untouched.
 file('/etc/systemd/system/infra-mail-pilot-'+name+'.timer','[Unit]\nDescription=MAIL07CR isolated accelerated schedule\n[Timer]\nOnActiveSec='+('5' if name=='backup' else '60')+'\nAccuracySec=1s\nUnit=infra-mail-pilot-'+name+'.service\n[Install]\nWantedBy=timers.target\n')
file('/etc/systemd/system/mail07cr-alert.service','[Service]\nType=oneshot\nExecStart=/usr/bin/touch /run/mail07cr-alert-fired\n')
run(['systemd-analyze','verify','/etc/systemd/system/infra-mail-pilot.service','/etc/systemd/system/infra-mail-pilot-backup.service','/etc/systemd/system/infra-mail-pilot-backup.timer','/etc/systemd/system/infra-mail-pilot-monitor.service','/etc/systemd/system/infra-mail-pilot-monitor.timer'])
run(['systemctl','daemon-reload']);run(['systemctl','enable','--now','infra-mail-pilot.service']);run(['systemctl','start','infra-mail-pilot-firewall.service'])
# First, demonstrate the original stale-export alert before any sealed export.
z=subprocess.run(['systemctl','start','infra-mail-pilot-monitor.service'],capture_output=True);assert z.returncode!=0
for _ in range(10):
 if pathlib.Path('/run/mail07cr-alert-fired').exists():break
 time.sleep(.2)
assert pathlib.Path('/run/mail07cr-alert-fired').exists()
# Preserve failure evidence, then let real timers run the corrected data path.
E.atomic(R/'evidence/monitor-before-fresh-backup.log',run(['journalctl','-u','infra-mail-pilot-monitor.service','--no-pager','-o','cat']).stdout)
run(['systemctl','start','infra-mail-pilot-backup.timer','infra-mail-pilot-monitor.timer'])
E.record(R/'evidence/operations-layout.json',{'original_backup_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'patched_backup_sha256':hashlib.sha256(patched.read_bytes()).hexdigest(),'lab_backup_sha256':hashlib.sha256(text.encode()).hexdigest(),'lab_monitor_sha256':hashlib.sha256(monitor.encode()).hexdigest(),'production_patch_only':'bounded native error propagation; success branch unchanged','lab_only_adaptations':['fixture paths/project','synthetic encryption recipient','isolated Docker-network fence instead of OVH nftables','accelerated independent timers'],'stale_monitor_and_alert_verified':True})
print('PASS isolated operational fixtures and stale alert; real timers armed')
