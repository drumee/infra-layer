#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Read-only host inventory. Never reads VPN private keys or container env."""
import datetime,hashlib,json,os,pathlib,subprocess
def run(a):
 p=subprocess.run(a,capture_output=True,timeout=60);return {'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')}
commands={
 'os':['cat','/etc/os-release'],'kernel':['uname','-a'],
 'module':['modinfo','wireguard'],'modules':['lsmod'],
 'packages':['dpkg-query','-W','-f=${Package} ${Version}\\n','wireguard-tools','wireguard','iproute2','nftables','kmod'],
 'package_candidates':['apt-cache','policy','wireguard-tools','wireguard','iproute2','nftables'],
 'interfaces':['ip','-j','-d','address','show'],
 'routes4':['ip','-j','-4','route','show','table','all'],'routes6':['ip','-j','-6','route','show','table','all'],
 'rules4':['ip','-j','-4','rule','show'],'rules6':['ip','-j','-6','rule','show'],
 'nss':['cat','/etc/nsswitch.conf'],'resolver':['cat','/etc/resolv.conf'],
 'ports':['ss','-lntup'],'nft':['nft','-j','list','ruleset'],
 'iptables':['iptables-save'],'ip6tables':['ip6tables-save'],
 'forwarding':['sysctl','net.ipv4.ip_forward','net.ipv6.conf.all.forwarding','net.ipv4.conf.all.rp_filter'],
 'docker_networks':['docker','network','ls','--format','{{json .}}'],
 'docker_versions':['docker','version','--format','{{json .Server}}'],
 'active_services':['systemctl','list-units','--type=service','--state=running','--no-pager','--plain'],
 'failed':['systemctl','--failed','--no-pager','--plain'],
 'timers':['systemctl','list-timers','--all','--no-pager'],
 'vpn_units':['systemctl','list-unit-files','wg*','*wireguard*','*openvpn*','*tailscale*','*zerotier*','--no-pager'],
 'cpu':['lscpu'],'memory':['free','-b'],'disk':['df','-B1','/','/etc','/var/lib'],
 'mounts':['findmnt','-J','-o','TARGET,SOURCE,FSTYPE,OPTIONS'],
 'network_units':['systemctl','show','networking.service','systemd-networkd.service','NetworkManager.service','--property=Id,ActiveState,FragmentPath'],
}
result={'contract':'infra-vpn.readonly-audit/1','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'host':os.uname().nodename,'commands':{}}
for n,a in commands.items():
 try:result['commands'][n]=run(a)
 except (OSError,subprocess.TimeoutExpired) as e:result['commands'][n]={'error':type(e).__name__}
ids=subprocess.check_output(['docker','network','ls','-q']).decode().split();result['docker_networks']=json.loads(subprocess.check_output(['docker','network','inspect',*ids]))
ids=subprocess.check_output(['docker','ps','-aq']).decode().split();result['containers']=[]
if ids:
 for x in json.loads(subprocess.check_output(['docker','inspect',*ids])):
  result['containers'].append({'id':x['Id'],'name':x['Name'],'image':x['Image'],'started':x['State']['StartedAt'],'running':x['State']['Running'],'health':x['State'].get('Health',{}).get('Status'),'network_ids':{k:v['NetworkID'] for k,v in x['NetworkSettings']['Networks'].items()}})
result['config_files']={}
for base in ['/etc/network','/etc/systemd/network','/etc/netplan','/etc/nftables.conf','/etc/network/interfaces','/etc/hostname','/etc/hosts']:
 p=pathlib.Path(base)
 for f in ([p] if p.is_file() else p.rglob('*') if p.is_dir() else []):
  if f.is_file() and not f.is_symlink():result['config_files'][str(f)]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'uid':f.stat().st_uid,'mode':oct(f.stat().st_mode&0o7777)}
result['vpn_config_presence']={p:pathlib.Path(p).exists() for p in ['/etc/wireguard','/etc/openvpn','/etc/tailscale']}
for name in ['infra-mail-pilot-backup','infra-mail-pilot-monitor','mail07cr-reception-observer-20261229','somanos-blog-backup']:
 result['commands']['unit-'+name]=run(['systemctl','show',name+'.service',name+'.timer','--property=Id,LoadState,ActiveState,Result,ExecMainStatus,LastTriggerUSec,NextElapseUSecRealtime,OnFailure'])
peer='159.173.81.93' if result['host']=='oxymot-fr' else '15.235.100.230';result['commands']['route_to_peer']=run(['ip','-j','route','get',peer]);result['provider_firewall']='not inspected: no provider firewall read API access established; ACME/DNS credentials are not reused'
print(json.dumps(result))
