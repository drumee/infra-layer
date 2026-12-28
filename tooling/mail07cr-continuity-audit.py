#!/usr/bin/env python3
"""Read-only continuity/persistence inventory; reports fingerprints, not stable IDs."""
import hashlib,json,os,pathlib,subprocess,datetime
os.umask(0o077)
r=pathlib.Path('/root/artifacts/infra-layer/MAIL-07C-R/hostname-migration-plan-20261228');assert r.is_dir()
def h(v):return hashlib.sha256(v.encode()).hexdigest()
def read(p):
 try:return pathlib.Path(p).read_text().strip()
 except OSError:return None
def cmd(a):return subprocess.check_output(a,text=True,timeout=20).strip()
cfg=json.loads(read('/srv/infra-mail-pilot/config.json'));ref=cfg['professional_activation'];b=pathlib.Path(ref['file']).read_bytes();receipt=json.loads(b);root=pathlib.Path(cfg['service']['deployment']['root']);s=root.stat()
provider=read('/var/lib/cloud/data/instance-id');dmi=read('/sys/class/dmi/id/product_uuid');disk=json.loads(cmd(['findmnt','-J','-T',str(root),'-o','UUID,FSTYPE,OPTIONS']))['filesystems'][0]
lock=json.loads(read('/opt/infra-mail-pilot/debian/profiles/mail/infra-source-lock.json'))
a={
 'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'hostname':{'static':cmd(['hostnamectl','--static']),'transient':cmd(['hostnamectl','--transient']),'approved':receipt['target_hostname']},
 'originalBindings':{'machineIdMatches':read('/etc/machine-id')==receipt['machine_id'],'dockerVersionMatches':cmd(['docker','version','--format','{{.Server.Version}}'])==receipt['docker_version'],'rootDeviceMatches':s.st_dev==receipt['root_dev'],'rootInodeMatches':s.st_ino==receipt['root_ino'],'originalApprovalDigestMatches':hashlib.sha256(b).hexdigest()==ref['sha256'],'filesystem':disk['fstype'],'writableMount':'ro' not in disk['options'].split(',')},
 'additionalCorroborationNotInOriginalReceipt':{'providerInstanceIdSHA256':h(provider) if provider else None,'dmiProductUUIDSHA256':h(dmi.lower()) if dmi else None,'providerAndDMIMatch':provider.lower()==dmi.lower() if provider and dmi else None,'rootFilesystemUUIDSHA256':h(disk['uuid']) if disk.get('uuid') else None},
 'installedPayload':{k:lock[k] for k in ['revision','version','sha256','acquisition'] if k in lock},
 'cloudHostnameState':{'effectivePreserveHostname':cmd(['cloud-init','query','merged_cfg.preserve_hostname'])=='true','cloudInitVersion':cmd(['cloud-init','--version']),'basePreserveHostnameFalse':'preserve_hostname: false' in (read('/etc/cloud/cloud.cfg') or ''),'setHostnameModulePresent':'- set_hostname' in (read('/etc/cloud/cloud.cfg') or ''),'updateHostnameModulePresent':'- update_hostname' in (read('/etc/cloud/cloud.cfg') or ''),'cachedPreviousHostname':read('/var/lib/cloud/data/previous-hostname'),'cachedSetHostname':json.loads(read('/var/lib/cloud/data/set-hostname'))},
 'originalReceipt':{'path':ref['file'],'mode':oct(pathlib.Path(ref['file']).stat().st_mode&0o777),'ownerUID':pathlib.Path(ref['file']).stat().st_uid,'fields':sorted(receipt)},
 'productionParametersChanged':False
}
(r/'continuity.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
