# SPDX-License-Identifier: AGPL-3.0-only
"""Frozen mail-professional-v1 metadata adapter; never invokes lifecycle actions."""
import base64,copy,uuid,re
from pathlib import Path
import engine as E
from engine import decode,file_bytes,safe_path,refuse,digest,snapshot,canonical
def inputs(profile):
 owners=(0,profile['uid']);cfg=decode(file_bytes(profile['configuration'],owners));root=cfg['service']['deployment']['root'];safe_path(root,owners)
 uid=cfg['service']['deployment']['owner_uid'];gid=cfg['service']['deployment']['owner_gid']
 if uid!=profile['uid'] or gid!=profile['gid']:refuse('HOST_IDENTITY_OWNER_MISMATCH')
 state=Path(root)/'durable/operator-state';prep=state/'prepared.json';p=decode(file_bytes(prep,owners));rev=p['revision']
 if not re.fullmatch('[a-f0-9]{64}',rev):refuse('HOST_IDENTITY_PREPARED_INVALID')
 candidate=Path(root)/'candidates'/rev/'prepared.json'
 if decode(file_bytes(candidate,owners))!=p or p['root']!=root:refuse('HOST_IDENTITY_PREPARED_INVALID')
 ref=cfg['professional_activation'];receipt=file_bytes(ref['file'],owners);rs=Path(ref['file']).stat();a=decode(receipt)
 if rs.st_mode&0o222 or digest(receipt)!=ref['sha256'] or a!=p['professional_activation']:refuse('HOST_IDENTITY_APPROVAL_MISMATCH')
 expected={'approval_id','contract','docker_version','environment','machine_id','root_dev','root_ino','target_hostname','transport_digest'}
 if set(a)!=expected or a['contract']!='drumee.mail-professional-activation/1' or a['transport_digest']!=p['transport_digest']:refuse('HOST_IDENTITY_APPROVAL_INVALID')
 paths={'configuration':profile['configuration'],'prepared':str(prep),'candidate':str(candidate),'hostname':profile['hostname_file'],'hosts':profile['hosts_file'],'cloud':profile['cloud_dropin']}
 files={k:{'path':v,'snapshot':snapshot(v,owners)} for k,v in paths.items()}
 # Source verification pins the complete installed legacy inventory plus its consumer reader.
 source=Path(profile['producer']);lock=decode(file_bytes(source/'infra-source-lock.json',owners));sdk=source/'.cache/consumer/node_modules/@drumee/infra-layer'
 sources={str(source/n):digest(file_bytes(source/n,owners)) for n in ['consumer.cjs','infra-source-lock.json','professional-activation.cjs','private-activation.cjs']}
 for n,h in lock['files'].items():
  if '..' in Path(n).parts or Path(n).is_absolute():refuse('HOST_IDENTITY_SOURCE_INVALID')
  f=sdk/n
  if digest(file_bytes(f,owners))!=h:refuse('HOST_IDENTITY_SOURCE_MISMATCH')
  sources[str(f)]=h
 preserved={str(Path(p['compose_file'])):digest(file_bytes(p['compose_file'],owners)),str(Path(root)/'durable/registry/public/current.json'):digest(file_bytes(Path(root)/'durable/registry/public/current.json',owners)),str(state/'runtime-revision'):digest(file_bytes(state/'runtime-revision',owners)),ref['file']:digest(receipt)}
 for n in p['files']:
  f=Path(root)/'candidates'/rev/n;preserved[str(f)]=digest(file_bytes(f,owners))
 return {'preserved':preserved,'root':root,'state':str(state),'receipt_path':ref['file'],'receipt':a,'receipt_sha256':digest(receipt),'prepared':p,'files':files,'sources':sources}

def newfiles(self):
 p=self.p;i=p['inputs'];a=copy.deepcopy(i['receipt']);a['target_hostname']=p['to'];a['approval_id']=str(uuid.uuid5(uuid.UUID(p['operation_id']),'successor'))
 receipt_path=str(Path(i['state'])/('professional-host-approval-'+p['operation_id']+'.json'));receipt=canonical(a)+b'\n';prep=copy.deepcopy(i['prepared']);prep['professional_activation']=a
 cfg=decode(base64.b64decode(i['files']['configuration']['snapshot']['bytes']));cfg['professional_activation']={'file':receipt_path,'sha256':digest(receipt)}
 files={}
 for n,b in [('configuration',canonical(cfg)+b'\n'),('prepared',canonical(prep)+b'\n'),('candidate',canonical(prep)+b'\n'),('hostname',(p['to']+'\n').encode()),('cloud',b'# Managed by drumee.host-identity/1\npreserve_hostname: true\n')]:
  old=i['files'][n];s=old['snapshot'];files[n]={'path':old['path'],'bytes':base64.b64encode(b).decode(),'sha256':digest(b),'uid':s.get('uid',0),'gid':s.get('gid',0),'mode':s.get('mode',0o644),'xattrs':s.get('xattrs',{})}
 # Public/local network aliases belong to their existing administrator/cloud
 # policy. Preserve them exactly rather than racing cloud-init user-data.
 s=i['files']['hosts']['snapshot'];b=base64.b64decode(s['bytes'])
 files['hosts']={'path':i['files']['hosts']['path'],'bytes':s['bytes'],'sha256':s['sha256'],'uid':s['uid'],'gid':s['gid'],'mode':s['mode'],'xattrs':s['xattrs']}
 files['successor']={'path':receipt_path,'bytes':base64.b64encode(receipt).decode(),'sha256':digest(receipt),'uid':self.profile['uid'],'gid':self.profile['gid'],'mode':0o400,'xattrs':{}}
 return files

def locks(p):
 root=p['inputs']['root']
 return [(Path(root).parent/('.mail-admin-'+digest(root.encode())+'.lock'),p['profile']['uid'],p['profile']['gid']), (Path(root)/'.mail-transport-lock',p['profile']['uid'],p['profile']['gid'])]

def preflight(system,profile,request):
 helper=Path(__file__).with_name('legacy-preflight.js');uid=str(profile['uid']);gid=str(profile['gid'])
 out=E.execute(['/usr/bin/setpriv','--reuid='+uid,'--regid='+gid,'--init-groups','/usr/bin/node',str(helper),profile['producer'],profile['configuration'],request],native=True)
 if decode(out.encode()).get('ok') is not True:refuse('HOST_IDENTITY_LEGACY_PREFLIGHT_FAILED')
