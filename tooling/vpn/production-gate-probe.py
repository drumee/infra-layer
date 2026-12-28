#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only evidence for the conditional VPN authorization. Never starts jobs."""
import datetime,hashlib,ipaddress,json,os,pathlib,re,subprocess
host=os.uname().nodename
assert host in ['oxymot-fr','somanos-com','testbox']
CUTOFF=1798467094000000  # accepted MAIL identity migration completion boundary
def call(a):return subprocess.check_output(a,timeout=60)
def unit(n):
 fields=['Id','ActiveState','Result','ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','LastTriggerUSec','NextElapseUSecRealtime','InvocationID','TriggeredBy','UnitFileState']
 v=dict(x.split('=',1) for x in call(['systemctl','show',n,*['--property='+x for x in fields]]).decode().splitlines() if '=' in x)
 interface='Timer' if n.endswith('.timer') else 'Service';path='/org/freedesktop/systemd1/unit/'+n.replace('-','_2d').replace('.','_2e')
 for k in (['LastTriggerUSec'] if interface=='Timer' else ['ExecMainStartTimestamp','ExecMainExitTimestamp']):
  raw=call(['busctl','get-property','org.freedesktop.systemd1',path,'org.freedesktop.systemd1.'+interface,k]).decode().split();assert len(raw)==2 and raw[0]=='t';v[k+'_raw']=int(raw[1])
 return v
def job(n):
 t=unit(n+'.timer');s=unit(n+'.service');trigger=t['LastTriggerUSec_raw'];start=s['ExecMainStartTimestamp_raw'];end=s['ExecMainExitTimestamp_raw']
 return {'timer':t,'service':s,'scheduled_success_after_migration':trigger>CUTOFF and 0<=start-trigger<=5000000 and end>=start and s['Result']=='success' and s['ExecMainStatus']=='0' and s['ActiveState']!='activating' and t['ActiveState']=='active'}
def stamp(s):return int(datetime.datetime.fromisoformat(s).timestamp()*1000000)
def receipt(base,name):
 b=pathlib.Path(base);x=json.loads((b/name).read_text());assert x['contract']=='drumee.mail-production-export/1';assert re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[a-f0-9]{32}\.gpg',x['file'])
 p=b/x['file'];assert p.is_file() and not p.is_symlink();h=hashlib.sha256()
 with p.open('rb') as f:
  for v in iter(lambda:f.read(1048576),b''):h.update(v)
 assert h.hexdigest()==x['sha256'] and p.stat().st_size==x['bytes'];return x
r={'contract':'infra-vpn.production-readiness/1','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':host,'read_only':True,'production_changes':False}
if host=='oxymot-fr':
 backup=job('infra-mail-pilot-backup');monitor=job('infra-mail-pilot-monitor');x=receipt('/srv/infra-mail-pilot-backups/production-exports','latest.json');start=backup['service']['ExecMainStartTimestamp_raw'];end=backup['service']['ExecMainExitTimestamp_raw']
 registry=json.loads(pathlib.Path('/srv/infra-mail-pilot/service/durable/registry/public/current.json').read_text());count=sum(not b.get('deleted',False) for b in registry['mailboxes'])
 messages=call(['journalctl','-u','infra-mail-pilot-monitor.service','-n','30','--no-pager','-o','json']);observations=[]
 for line in messages.splitlines():
  entry=json.loads(line)
  try:m=json.loads(entry.get('MESSAGE',''))
  except (ValueError,TypeError):continue
  if isinstance(m,dict) and {'at','critical','warnings','pilot_only_stop'}<=m.keys():observations.append({k:m[k] for k in ['at','critical','warnings','pilot_only_stop']})
 nominal=bool(observations) and not observations[-1]['critical'] and not observations[-1]['warnings'] and observations[-1]['pilot_only_stop'] is False
 r['mail']={'backup':backup,'monitor':monitor,'monitor_last_report':observations[-1] if observations else None,'monitor_nominal':nominal and monitor['scheduled_success_after_migration'],'source_export':x,'export_hash_verified':True,'export_count_matches_registry':x['mailboxes']==count,'export_matches_service_window':start<=stamp(x['at'])<=end+5000000,'new_scheduled_backup_proven':backup['scheduled_success_after_migration'] and start<=stamp(x['at'])<=end+5000000}
 r['mail']['local_mail_gate_pass']=r['mail']['new_scheduled_backup_proven'] and r['mail']['monitor_nominal'] and r['mail']['export_count_matches_registry']
elif host=='testbox':
 pull=job('infra-mail-production-pull');x=receipt(str(pathlib.Path.home()/'backups/infra-layer/mail-production'),'last-success.json');start=pull['service']['ExecMainStartTimestamp_raw'];end=pull['service']['ExecMainExitTimestamp_raw']
 r['mail']={'pull':pull,'offhost_export':x,'offhost_hash_verified':True,'copy_matches_scheduled_service_window':pull['scheduled_success_after_migration'] and start<=stamp(x['copied_at'])<=end+5000000,'inner_payload_integrity':'must verify the new scheduled export after source/copy correlation; ciphertext hashing alone is insufficient'}
if host!='testbox':
 ip='15.235.100.230' if host=='oxymot-fr' else '159.173.81.93';peer='159.173.81.93' if host=='oxymot-fr' else '15.235.100.230';interface='ens3' if host=='oxymot-fr' else 'ens16'
 interfaces=json.loads(call(['ip','-j','address','show']));routes=json.loads(call(['ip','-j','-4','route','show','table','all']));conflicts=[]
 for x in routes:
  if x.get('dst','default')=='default':continue
  try:n=ipaddress.ip_network(x['dst'],strict=False)
  except ValueError:continue
  if n.prefixlen and any(ipaddress.ip_address(a) in n for a in ['10.200.0.1','10.200.0.2']):conflicts.append(x)
 route=json.loads(call(['ip','-j','route','get',peer]))[0];nft=json.loads(call(['nft','-j','list','ruleset']))['nftables'];sockets=call(['ss','-H','-uan']).decode()
 paths=['/etc/infra-vpn','/var/lib/infra-vpn','/usr/local/lib/infra-vpn']+['/etc/systemd/system/'+n for n in ['infra-vpn.service','infra-vpn-firewall.service','infra-vpn-health.service','infra-vpn-health.timer']]
 r['preconditions']={'public_ipv4_matches':any(x['ifname']==interface and any(a.get('local')==ip for a in x['addr_info']) for x in interfaces),'peer_public_route_matches':route.get('dev')==interface and route.get('prefsrc')==ip,'no_private_route_conflict':not conflicts,'no_tunnel_interface':not any(x['ifname']=='wg-infra' for x in interfaces),'no_owned_table_collision':not any(x.get('table',{}).get('name')=='infra_vpn' for x in nft),'no_anchor_collision':not any(x.get('rule',{}).get('comment')=='INFRA-VPN-01:wg-infra:transport' for x in nft),'ports_available':not re.search(r':(?:51820|51821)\s',sockets),'new_paths_absent':all(not pathlib.Path(p).exists() and not pathlib.Path(p).is_symlink() for p in paths)}
 r['public_peer_route']=route;r['present_new_paths']=[p for p in paths if pathlib.Path(p).exists()]
print(json.dumps(r))
