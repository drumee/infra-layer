#!/usr/bin/env python3
"""Actual Ghost 6/MySQL through the unchanged private byte connectors."""
import importlib.util,pathlib,sys,secrets
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]};directory=PRIVATE/'ghost';directory.mkdir(mode=0o700,exist_ok=True);name='mail08-ghost';images=json.loads((R/'inputs/application-images.json').read_text())['image_ids']
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('ghost.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
def write(p,v):p.write_text(v if isinstance(v,str) else json.dumps(v));p.chmod(0o600)
mem=int(next(line.split()[1] for line in pathlib.Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemAvailable:')));minimum=250 if (directory/'setup-ok').exists() else 600;check('laboratory-memory-admission-'+str(minimum)+'MiB',mem>=minimum*1024)
before=json.loads(run(['docker','inspect',*['mail08-authority-'+role+'-1' for role in ['postfix','dovecot','opendkim','policy']]]).stdout);before={c['Name']:(c['Id'],c['State']['StartedAt']) for c in before}
if not (directory/'owner.json').exists():
 write(directory/'owner.json',{'username':'second@oxymot.fr','password':secrets.token_urlsafe(36)})
 for key in ['db-password','db-root-password']:write(directory/key,secrets.token_urlsafe(36))
 write(directory/'smtp-password',json.loads((PRIVATE/'passwords.json').read_text())['ghost-somanos'])
 config={'mail':{'transport':'SMTP','from':'contact@somanos.com','options':{'host':'127.0.0.1','port':1588,'secure':False,'requireTLS':True,'auth':{'user':'ghost-somanos'},'tls':{'servername':'mail.oxymot.fr','rejectUnauthorized':True,'ca':(B/'keys/ca.pem').read_text()},'connectionTimeout':5000,'socketTimeout':10000}}};write(directory/'config.json',config)
 env={'NODE_ENV':'production','NODE_OPTIONS':'--max-old-space-size=256','url':'https://somanos.mail08.invalid/blog/','server__host':'0.0.0.0','server__port':'2368','database__client':'mysql','database__connection__host':'db','database__connection__user':'ghost','database__connection__database':'ghost','database__connection__password_FILE':'/run/secrets/db-password','database__pool__min':'0','database__pool__max':'2','mail__options__auth__pass_FILE':'/run/secrets/smtp-password','privacy__useGravatar':'false','privacy__useUpdateCheck':'false','privacy__useRpcPing':'false','privacy__useIndexNow':'false','logging__level':'warn'}
 spec={'services':{'db':{'image':images[1],'environment':{'MYSQL_DATABASE':'ghost','MYSQL_USER':'ghost','MYSQL_ROOT_HOST':'localhost','MYSQL_PASSWORD_FILE':'/run/secrets/db-password','MYSQL_ROOT_PASSWORD_FILE':'/run/secrets/db-root-password'},'volumes':['db:/var/lib/mysql',str(directory/'db-password')+':/run/secrets/db-password:ro',str(directory/'db-root-password')+':/run/secrets/db-root-password:ro'],'networks':['backend'],'command':['--innodb-buffer-pool-size=67108864','--max-connections=8','--performance-schema=OFF','--mysqlx=OFF'],'healthcheck':{'test':['CMD-SHELL','MYSQL_PWD=$$(cat /run/secrets/db-password) mysql -h127.0.0.1 -ughost ghost -Nse "SELECT 1" >/dev/null 2>&1'],'interval':'3s','timeout':'5s','retries':60},'mem_limit':'256m'},'ghost':{'image':images[0],'environment':env,'volumes':['content:/var/lib/ghost/content',str(directory/'config.json')+':/var/lib/ghost/config.production.json:ro',str(directory/'db-password')+':/run/secrets/db-password:ro',str(directory/'smtp-password')+':/run/secrets/smtp-password:ro'],'networks':['backend'],'depends_on':{'db':{'condition':'service_healthy'}},'mem_limit':'384m'}},'volumes':{'db':{},'content':{}},'networks':{'backend':{'name':name+'-backend','internal':True,'ipam':{'config':[{'subnet':'10.248.81.0/24'}]}}}}
 for service in spec['services'].values():service.update(cpus=1.0,pids_limit=128,restart='no',logging={'driver':'json-file','options':{'max-size':'2m','max-file':'2'}},labels={'org.drumee.qualification':'mail08'})
 write(directory/'compose.json',spec)
if '--mysql-debian' in sys.argv:
 assert not (directory/'setup-ok').exists(),'never replace an initialized application database'
 previous=directory/'compose-mysql84.json';assert not previous.exists();previous.write_bytes((directory/'compose.json').read_bytes());previous.chmod(0o600)
 spec=json.loads(previous.read_text());spec['services']['db']['image']=json.loads((R/'inputs/mysql-debian-image.json').read_text())['image_ids'][0];spec['services']['db']['volumes'][0]='db-debian:/var/lib/mysql';spec['volumes']['db-debian']={};write(directory/'compose.json',spec)
run(['docker','compose','-p',name,'-f',directory/'compose.json','up','-d'],timeout=600)
if not run(['docker','container','inspect','mail08-smtp-link'],ok=False).returncode==0:
 run(['docker','run','-d','--name','mail08-smtp-link','--label','org.drumee.qualification=mail08','--network','container:mail08-ghost-ghost-1','--user','23200:23200','--cap-drop','ALL','--security-opt','no-new-privileges','--read-only','--memory','64m','--pids-limit','32','--mount','type=bind,source=/run/mail08-smtp,target=/run/ghost-smtp,readonly','--mount','type=bind,source='+str(INFRA/'deployment/blog01ir/loopback.cjs')+',target=/loopback.cjs,readonly','--entrypoint','node','sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','/loopback.cjs'])
api_script=G/'ghost-api.cjs';api_script.write_text((INFRA/'test/mail-service/ghost-api.cjs').read_text().replace('ghost.mail04.invalid','somanos.mail08.invalid').replace('MAIL04','MAIL08'));api_script.chmod(0o600)
def api(action):return json.loads(run(['docker','run','--rm','-i','--network',name+'-backend','--user','1000:1000','--cap-drop','ALL','--security-opt','no-new-privileges','--memory','64m','--pids-limit','32','--mount','type=bind,source='+str(api_script)+',target=/lab/ghost-api.cjs,readonly','--mount','type=bind,source='+str(directory)+',target=/private','--entrypoint','node','sha256:290d34cd5ff096381fc83f3995cd9e0df7731a284c2198e0181790806b898b36','/lab/ghost-api.cjs'],input=json.dumps({'action':action}).encode()).stdout)
for _ in range(90):
 try:
  result=api('roles')
  if result['status'] in [200,401,403]:break
 except RuntimeError:pass
 time.sleep(2)
check('actual-ghost-admin-http-responds',result['status'] in [200,401,403])
if not (directory/'setup-ok').exists():
 result=api('setup');check('actual-owner-setup-remains-private',result['status'] in [200,201]);write(directory/'setup-ok','yes')
result=api('reset');check('ghost-transactional-reset-request-accepted',result['status'] in [200,201])
for _ in range(60):
 result=probe(dict(action='imap',user='second@oxymot.fr',tag='somanos.mail08.invalid'))
 if result.get('messages'):break
 time.sleep(.5)
check('actual-ghost-email-received-in-controlled-imaps-mailbox',bool(result.get('messages')))
check('actual-ghost-reset-email-signed-by-native-dkim',any(message['dkim_count'] for message in result.get('messages',[])))
after=json.loads(run(['docker','inspect',*before]).stdout);check('ghost-startup-did-not-change-provider-lifecycles',all((c['Id'],c['State']['StartedAt'])==before[c['Name']] for c in after))
check('application-network-internal-and-no-publications',json.loads(run(['docker','network','inspect',name+'-backend']).stdout)[0]['Internal'] and all(not c['HostConfig']['PortBindings'] for c in json.loads(run(['docker','inspect','mail08-ghost-ghost-1','mail08-ghost-db-1','mail08-smtp-link']).stdout)))
report.update(status='PASS_ACTUAL_GHOST_PRIVATE_TRANSACTION',ghost_version='6.85.1',mysql_version='8.0.44' if (directory/'compose-mysql84.json').exists() else '8.4',internet_egress=False);save('ghost.json',report)
