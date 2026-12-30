#!/usr/bin/env python3
"""Bounded production VPN reception; no consumer lifecycle calls or secrets."""
import base64,contextlib,datetime,hashlib,io,json,os,pathlib,socket,subprocess,time
os.umask(0o077)
R=pathlib.Path('/root/artifacts/infra-layer/INFRA-VPN-01/production-20261230-01')
def call(a):return subprocess.check_output(a,timeout=60).decode()
def js(a):return json.loads(call(a))
def clean(v):
 if isinstance(v,list):return [clean(x) for x in v]
 if isinstance(v,dict):return {k:({} if k=='counter' else clean(x)) for k,x in v.items() if k not in ['handle','metainfo','packets','bytes','expires']}
 return v
def base_rules(a):
 rows=json.loads(a['commands']['nft']['stdout'])['nftables'];out=[]
 for x in rows:
  if 'metainfo' in x:continue
  if any(v.get('table')=='infra_vpn' or (k=='table' and v.get('name')=='infra_vpn') or v.get('comment')=='INFRA-VPN-01:wg-infra:transport' for k,v in x.items() if isinstance(v,dict)):continue
  out.append(x)
 return clean(out)
def routes(a,k):return clean([x for x in json.loads(a['commands'][k]['stdout']) if x.get('dev')!='wg-infra'])
before=json.loads((R/'evidence/before.json').read_text())
# The audited helper is supplied through an authenticated administrative channel.
stream=io.StringIO()
with contextlib.redirect_stdout(stream):exec(compile(base64.b64decode(os.environ['VPN_AUDIT_B64']),'audit.py','exec'),{})
after=json.loads(stream.getvalue());(R/'evidence/after.json').write_text(stream.getvalue())
c=json.loads(pathlib.Path('/etc/infra-vpn/peer.json').read_text());peer=c['peer_address'].split('/')[0];local=c['address'].split('/')[0]
denies={}
for port in [22,587,3306]:
 s=socket.socket();s.settimeout(1);s.bind((local,0));start=time.monotonic()
 try:s.connect((peer,port));denies[str(port)]={'denied':False}
 except OSError as e:denies[str(port)]={'denied':True,'error':type(e).__name__,'seconds':round(time.monotonic()-start,3)}
 finally:s.close()
health=json.loads(call(['/usr/local/lib/infra-vpn/vpn.py','health']))
units={}
for n in ['infra-vpn.service','infra-vpn-firewall.service','infra-vpn-health.service','infra-vpn-health.timer']:
 d=dict(x.split('=',1) for x in call(['systemctl','show',n,'--property=Id,ActiveState,Result,ExecMainStatus,ExecMainStartTimestamp,ExecMainExitTimestamp,LastTriggerUSec,UnitFileState,Requires,Wants,After,Before']).splitlines() if '=' in x)
 if n in ['infra-vpn-health.timer','infra-vpn-health.service']:
  path='/org/freedesktop/systemd1/unit/'+n.replace('-','_2d').replace('.','_2e');interface='Timer' if n.endswith('timer') else 'Service'
  for k in (['LastTriggerUSec'] if interface=='Timer' else ['ExecMainStartTimestamp','ExecMainExitTimestamp']):
   raw=call(['busctl','get-property','org.freedesktop.systemd1',path,'org.freedesktop.systemd1.'+interface,k]).split();assert raw[0]=='t';d[k+'_raw']=int(raw[1])
 units[n]=d
t=units['infra-vpn-health.timer'];s=units['infra-vpn-health.service']
scheduled=t['LastTriggerUSec_raw']>0 and 0<=s['ExecMainStartTimestamp_raw']-t['LastTriggerUSec_raw']<=5000000 and s['ExecMainExitTimestamp_raw']>=s['ExecMainStartTimestamp_raw'] and s['ExecMainStatus']=='0' and s['Result']=='success'
m=json.loads((R/'evidence/accepted-manifest.json').read_text());installed={}
for src in ['vpn.py','infra-vpn.service','infra-vpn-firewall.service','infra-vpn-health.service','infra-vpn-health.timer']:
 p=pathlib.Path('/usr/local/lib/infra-vpn/vpn.py' if src=='vpn.py' else '/etc/systemd/system/'+src);h=hashlib.sha256(p.read_bytes()).hexdigest();installed[src]={'sha256':h,'matches':h==m['files']['deployment/vpn/'+src]['sha256'],'mode':oct(p.stat().st_mode&0o777)}
keys={}
for p in [pathlib.Path('/etc/infra-vpn'),pathlib.Path('/etc/infra-vpn/keys'),pathlib.Path(c['private_key_file']),pathlib.Path('/etc/infra-vpn/peer.json')]:keys[str(p)]={'uid':p.stat().st_uid,'mode':oct(p.stat().st_mode&0o777)}
checks={'containers_unchanged':before['containers']==after['containers'],'docker_networks_unchanged':before['docker_networks']==after['docker_networks'],'network_config_files_unchanged':before['config_files']==after['config_files'],'forwarding_unchanged':before['commands']['forwarding']==after['commands']['forwarding'],'base_firewall_unchanged':base_rules(before)==base_rules(after),'default_and_existing_routes_unchanged':all(routes(before,k)==routes(after,k) for k in ['routes4','routes6']),'policy_rules_unchanged':all(before['commands'][k]['stdout']==after['commands'][k]['stdout'] for k in ['rules4','rules6']),'nss_resolver_unchanged':all(before['commands'][k]['stdout']==after['commands'][k]['stdout'] for k in ['nss','resolver']),'health_pass':health['ok'],'real_health_timer_success':scheduled,'installed_payload_matches':all(x['matches'] for x in installed.values()),'applications_denied':all(x['denied'] for x in denies.values()),'enabled':all(units[n]['UnitFileState']=='enabled' for n in ['infra-vpn.service','infra-vpn-firewall.service','infra-vpn-health.timer']),'private_key_permissions':keys[c['private_key_file']]=={'uid':0,'mode':'0o600'}}
out={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':os.uname().nodename,'checks':checks,'all_checks_pass':all(checks.values()),'installed':installed,'permissions':keys,'units':units,'application_denies':denies,'public_key':call(['wg','show','wg-infra','public-key']).strip(),'peers':call(['wg','show','wg-infra','peers']).split(),'allowed_ips':call(['wg','show','wg-infra','allowed-ips']).strip(),'endpoint':call(['wg','show','wg-infra','endpoints']).strip(),'latest_handshakes':call(['wg','show','wg-infra','latest-handshakes']).strip(),'transfer':call(['wg','show','wg-infra','transfer']).strip(),'route':js(['ip','-j','route','get',peer]),'package':call(['dpkg-query','-W','-f=${Package} ${Version}','wireguard-tools']),'fences':js(['nft','-j','list','table','inet','infra_vpn']),'lab_only':['rogue-peer injection','rotation/revocation','full rollback failure scenarios','Docker-origin transit injection'],'production_full_reboot_performed':False}
(R/'evidence/reception-public.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='fences'}))
