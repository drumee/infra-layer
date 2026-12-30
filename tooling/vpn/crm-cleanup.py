#!/usr/bin/env python3
"""One-shot, explicitly scoped abandoned CRM removal; never removes data."""
import datetime,hashlib,json,os,pathlib,subprocess,sys,tarfile
os.umask(0o077)
ROOT=pathlib.Path('/root/artifacts/infra-layer/OXY-CRM-CLEANUP-01/production-20261230-01')
PROJECT='oxymot-crm-prod'
NAMES=['worker','server','db','redis']
NETWORKS=[PROJECT+'_default',PROJECT+'_frontend']
VOLUMES=[PROJECT+'_db-data',PROJECT+'_redis-data',PROJECT+'_server-local-data']
assert os.geteuid()==0 and os.uname().nodename=='oxymot-fr' and ROOT.is_dir()
def call(a):return subprocess.check_output(a,timeout=180).decode()
def js(a):return json.loads(call(a))
def save(name,v):
 p=ROOT/'evidence'/name;p.write_text(json.dumps(v,indent=2)+'\n');p.chmod(0o600)
def files(base):
 p=pathlib.Path(base);out={}
 if p.exists():
  for f in sorted(p.rglob('*')):
   if f.is_file() and not f.is_symlink():
    h=hashlib.sha256()
    with f.open('rb') as s:
     for b in iter(lambda:s.read(1048576),b''):h.update(b)
    out[str(f)]={'bytes':f.stat().st_size,'sha256':h.hexdigest()}
 return out
def snapshot():
 ids=call(['docker','ps','-aq']).split();raw=js(['docker','inspect',*ids]);crm=[x for x in raw if x['Config'].get('Labels',{}).get('com.docker.compose.project')==PROJECT]
 nets=js(['docker','network','inspect',*call(['docker','network','ls','-q']).split()])
 result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'containers':[{'id':x['Id'],'name':x['Name'],'image':x['Image'],'state':x['State']['Status'],'started':x['State']['StartedAt'],'health':x['State'].get('Health',{}).get('Status'),'project':x['Config'].get('Labels',{}).get('com.docker.compose.project'),'mounts':x['Mounts'],'restart':x['HostConfig']['RestartPolicy']} for x in raw], 'networks':nets,'volumes':js(['docker','volume','inspect',*call(['docker','volume','ls','-q']).split()]),'images':sorted(call(['docker','image','ls','-q','--no-trunc']).split()),'backups':{},'config':files('/home/debian/oxymot-crm-prod'),'volume_files':{},'memory':call(['free','-b']),'disk':call(['df','-B1','/']),'load':pathlib.Path('/proc/loadavg').read_text(),'stats':call(['docker','stats','--no-stream','--format','{{json .}}']),'mail_units':{}}
 for name in ['oxymot-crm-backups','oxymot-crm-local-backups','backups/oxymot-espocrm-local']:result['backups'].update(files('/home/debian/'+name))
 for v in VOLUMES:
  data=js(['docker','volume','inspect',v])[0];result['volume_files'].update(files(data['Mountpoint']))
 for n in ['infra-mail-pilot-backup','infra-mail-pilot-monitor']:
  for ext in ['service','timer']:
   u=n+'.'+ext;result['mail_units'][u]=call(['systemctl','cat',u])
 result['crm_backup_timer']=call(['systemctl','show','oxymot-crm-backup.timer','--property=ActiveState,UnitFileState'])
 return result,crm
phase=sys.argv[1]
if phase=='before':
 r,crm=snapshot();assert len(crm)==4
 assert {x['Config']['Labels']['com.docker.compose.service'] for x in crm}==set(NAMES)
 assert all(x['Name']=='/'+PROJECT+'-'+x['Config']['Labels']['com.docker.compose.service']+'-1' for x in crm)
 # Full inspect and source config contain secrets; root-only recovery, never stdout/Git.
 save('crm-inspect-private.json',crm)
 with tarfile.open(ROOT/'work/recovery-config.tar.gz','w:gz') as t:
  for p in ['/home/debian/oxymot-crm-prod','/etc/systemd/system/oxymot-crm-backup.service','/etc/systemd/system/oxymot-crm-backup.timer']:t.add(p,arcname=p.lstrip('/'))
 assert all(not x['State']['Running'] for x in crm), 'CRM unexpectedly running: review before removal'
 save('before-private.json',r)
 print(json.dumps({'containers':[{k:x[k] for k in ['id','name','image','state','restart']} for x in r['containers'] if x['project']==PROJECT],'backup_files':len(r['backups']),'volume_files':len(r['volume_files']),'crm_backup_timer':r['crm_backup_timer'],'active_crm_count':0}))
elif phase=='remove':
 old=json.loads((ROOT/'evidence/before-private.json').read_text());r,crm=snapshot()
 expected=[x for x in old['containers'] if x['project']==PROJECT]
 assert {x['Id'] for x in crm}=={x['id'] for x in expected}
 assert all(not x['State']['Running'] for x in crm)
 assert 'ActiveState=inactive' in r['crm_backup_timer'] and 'UnitFileState=disabled' in r['crm_backup_timer']
 assert old['config']==r['config'] and old['backups']==r['backups'] and old['volume_files']==r['volume_files']
 for n in r['networks']:
  if n['Name'] in NETWORKS:
   assert n.get('Labels',{}).get('com.docker.compose.project')==PROJECT
   assert set(n.get('Containers',{}))<={x['Id'] for x in crm}
 # Stopped containers' restart policies cannot recreate deleted containers.
 for x in crm:call(['docker','rm',x['Id']])
 for n in NETWORKS:
  net=js(['docker','network','inspect',n])[0];assert not net.get('Containers');call(['docker','network','rm',n])
 after,_=snapshot();save('after-private.json',after)
 assert old['config']==after['config'] and old['backups']==after['backups'] and old['volume_files']==after['volume_files']
 assert old['volumes']==after['volumes'] and old['images']==after['images'] and old['mail_units']==after['mail_units']
 assert [x for x in old['containers'] if x['project']!=PROJECT]==after['containers']
 remaining={x['Name']:x for x in after['networks']}
 assert all(n not in remaining for n in NETWORKS)
 assert all(x==remaining[x['Name']] for x in old['networks'] if x['Name'] not in NETWORKS)
 out={'at':after['at'],'pass':True,'removed_containers':expected,'removed_networks':NETWORKS,'preserved_volumes':VOLUMES,'backup_files_verified':len(after['backups']),'volume_files_verified':len(after['volume_files']),'preserved_backup_inventory':after['backups'],'config_hashes_unchanged':True,'all_volumes_images_unchanged':True,'mail_units_unchanged':True,'neighbour_containers_unchanged':True,'remaining_containers':len(after['containers']),'resources':{'before':{k:old[k] for k in ['memory','disk','load','stats']},'after':{k:after[k] for k in ['memory','disk','load','stats']},'active_crm_before':0,'note':'CRM already stopped: no active CPU/RAM release attributable to removal. Volumes/images intentionally retained; host free-space change is observational.'}}
 save('cleanup-public.json',out);print(json.dumps(out))
else:raise ValueError('phase')
