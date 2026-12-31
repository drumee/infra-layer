#!/usr/bin/env python3
"""Stop only MAIL-08 laboratory resources and preserve their private recovery inputs."""
import datetime,hashlib,json,os,pathlib,re,subprocess,time
os.umask(0o077)
G=pathlib.Path('/home/lab/artifacts/infra-layer/MAIL-08/candidate-20261230-01');R=pathlib.Path('/var/lib/mail08-lab');report={'checks':[],'production_modified':False}
assert os.geteuid()==0 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
def run(a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=240)
 if ok and p.returncode:
  f=G/'evidence'/('cleanup-failure-'+str(time.time_ns())+'.log');f.write_bytes(p.stdout+p.stderr);os.chown(f,1000,1000);raise RuntimeError('OWNED_CLEANUP_FAILED '+str(a[:3]))
 return p
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});f=G/'evidence/cleanup.json';f.write_text(json.dumps(report,indent=2));os.chown(f,1000,1000);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
active=json.loads((G/'inputs/producer-active.json').read_text());assert re.fullmatch('producer-release-[0-9]{2}',active['directory']);P=G/'work'/active['directory'];C=G/'work/native/config.json';assert json.loads(C.read_text())['service']['deployment']['project']=='mail08-authority'
observed=json.loads(run(['sudo','-n','-u','lab','node',P/'profiles/mail/lifecycle.cjs','doctor','--config',C]).stdout)
report['supervision_alerts']=[a['code'] for a in observed['alerts']];check('final-supervision-coherent-with-recorded-negative-test-alerts',observed['administration']['available'] and not observed['administration'].get('pending_operation') and set(report['supervision_alerts'])<=set(['MAIL_CERTIFICATE_EXPIRES_30_DAYS','MAIL_AUTH_FAILURES','MAIL_ACCOUNT_RATE_LIMIT']))
report['queue']=json.loads(b'['+b','.join(run(['docker','exec','mail08-authority-postfix-1','postqueue','-c','/config','-j']).stdout.splitlines())+b']')
run(['sudo','-n','-u','lab','node',P/'profiles/mail/lifecycle.cjs','stop','--config',C,'--execute'])
for project in ['mail08-authority-fixtures','mail08-ghost']:
 ids=run(['docker','ps','-aq','--filter','label=com.docker.compose.project='+project]).stdout.decode().split();assert len(ids)==2
 data=json.loads(run(['docker','inspect',*ids]).stdout);assert all(c['Name'].startswith('/mail08-') for c in data);run(['docker','stop',*ids])
link=json.loads(run(['docker','inspect','mail08-smtp-link']).stdout)[0];assert link['Config']['Labels']['org.drumee.qualification']=='mail08';run(['docker','stop',link['Id']])
run(['systemctl','stop','mail08-lab-client.service','mail08-lab-server.service'])
runtime=G/'work/infra/deployment/blog01ir/vpn.py'
for role in ['b','a']:
 prefix=['ip','netns','exec','mail08-b'] if role=='b' else []
 for operation in ['down','firewall-down']:run(prefix+['python3','-B',runtime,'--config',R/role/'peer.json',operation])
run(['nft','delete','table','inet','m08_guard']);run(['ip','link','delete','m8-a']);run(['ip','netns','delete','mail08-b'])
neighbors=[c for c in json.loads((R/'neighbours.json').read_text()) if not c['name'].startswith('/mail08-')];current=json.loads(run(['docker','inspect',*[c['id'] for c in neighbors]]).stdout);before={c['id']:c for c in neighbors}
check('all-preexisting-neighbor-IDs-images-start-times-preserved',all(before[c['Id']]['image']==c['Image'] and before[c['Id']]['started']==c['State']['StartedAt'] for c in current))
check('host-default-route-restored-exactly',json.loads(run(['ip','-j','route','show','default']).stdout)==json.loads((R/'defaults.json').read_text()))
check('host-forwarding-settings-preserved',run(['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding']).stdout.decode()==(R/'forwarding.txt').read_text())
check('owned-vpn-policy-removed',run(['nft','list','table','inet','infra_vpn'],False).returncode!=0 and run(['ip','link','show','wg-m08'],False).returncode!=0)
names=run(['docker','ps','-q','--filter','name=mail08-']).stdout.strip();check('all-owned-laboratory-containers-stopped',not names)
archive=G/'work/private/network-runtime.tar';run(['tar','-cf',archive,'-C','/','etc/mail08-lab','etc/mail08-smtp','var/lib/mail08-lab','usr/local/lib/mail08-smtp','etc/systemd/system/mail08-lab-client.service','etc/systemd/system/mail08-lab-server.service']);archive.chmod(0o600);os.chown(archive,1000,1000)
home=G/'work/private/gpg-public';keys=run(['sudo','-n','-u','lab','gpg','--homedir',home,'--batch','--with-colons','--list-keys']).stdout.decode().splitlines();fingerprints=[line.split(':')[9] for line in keys if line.startswith('fpr:')];assert len(fingerprints)==1
run(['sudo','-n','-u','lab','gpg','--homedir',home,'--batch','--trust-model','always','--recipient',fingerprints[0],'--output',str(archive)+'.gpg','--encrypt',archive])
report.update(status='PASS_SCOPED_LABORATORY_SHUTDOWN',neighbors_preserved=len(neighbors),memory_available_kib=int(next(l.split()[1] for l in pathlib.Path('/proc/meminfo').read_text().splitlines() if l.startswith('MemAvailable:'))),volumes_images_and_backups_deleted=False);check('recovery-inputs-encrypted-for-retention',True)
