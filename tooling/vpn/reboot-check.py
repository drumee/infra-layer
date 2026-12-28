#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""LAB reboot/health persistence; this script never accepts a production host."""
import base64,datetime,hashlib,json,os,pathlib,subprocess,sys,time
os.umask(0o077)
R=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert str(R)=='/root/artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01';assert pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='infra-vpn-01-isolated-20261228'
S=R/'work';result=json.loads((R/'evidence/lab-result.json').read_text());B=pathlib.Path(result['fixture']);code=S/'deployment/vpn/vpn.py'
def run(a,ok=True):
 p=subprocess.run(list(map(str,a)),capture_output=True,timeout=60)
 if ok and p.returncode:raise RuntimeError('REBOOT_CHECK_COMMAND_FAILED '+str(a[:3]))
 return p.stdout
def snapshot():
 out={'boot_id':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'profiles':{},'public_key_fingerprints':{},'key_modes':{},'default':run(['ip','-j','route','show','default']).decode()}
 for n in ['a','b']:
  f=B/(n+'.json');cfg=json.loads(f.read_text());out['profiles'][n]=hashlib.sha256(f.read_bytes()).hexdigest();key=pathlib.Path(cfg['private_key_file']);p=subprocess.run(['wg','pubkey'],input=key.read_bytes(),capture_output=True,check=True).stdout;out['public_key_fingerprints'][n]=hashlib.sha256(base64.b64decode(p)).hexdigest();out['key_modes'][n]=key.stat().st_mode&0o777
 return out
if sys.argv[1]=='prepare':
 fixture=f'''[Unit]
Description=Isolated VPN lab underlay only
Before=infra-vpn-firewall.service infra-vpn-lab-peer.service
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/bin/python3 {S}/tooling/vpn/fixture.py up
ExecStop=/usr/bin/python3 {S}/tooling/vpn/fixture.py down
[Install]
WantedBy=multi-user.target
'''
 peer=f'''[Unit]
Description=Second isolated lab peer namespace
After=infra-vpn-lab-fixture.service
Requires=infra-vpn-lab-fixture.service
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStartPre=/usr/bin/ip netns exec vpn01-b /usr/bin/python3 {code} --config {B}/b.json firewall-up
ExecStart=/usr/bin/ip netns exec vpn01-b /usr/bin/python3 {code} --config {B}/b.json up
ExecStop=/usr/bin/ip netns exec vpn01-b /usr/bin/python3 {code} --config {B}/b.json down
ExecStopPost=/usr/bin/ip netns exec vpn01-b /usr/bin/python3 {code} --config {B}/b.json firewall-down
[Install]
WantedBy=multi-user.target
'''
 U=pathlib.Path('/etc/systemd/system');(U/'infra-vpn-lab-fixture.service').write_text(fixture);(U/'infra-vpn-lab-peer.service').write_text(peer);d=U/'infra-vpn-firewall.service.d';d.mkdir(exist_ok=True);(d/'lab.conf').write_text('[Unit]\nAfter=infra-vpn-lab-fixture.service\nRequires=infra-vpn-lab-fixture.service\n')
 run(['systemd-analyze','verify',*map(str,U.glob('infra-vpn*.service'))]);run(['systemctl','daemon-reload']);run(['systemctl','enable','infra-vpn-lab-fixture.service','infra-vpn-lab-peer.service'])
 (R/'evidence/pre-reboot.json').write_text(json.dumps(snapshot(),indent=2)+'\n');print('LAB boot preconditions captured; host must mirror evidence before reboot')
elif sys.argv[1]=='post':
 old=json.loads((R/'evidence/pre-reboot.json').read_text());now=snapshot();assert old['boot_id']!=now['boot_id'] and all(old[k]==now[k] for k in ['profiles','public_key_fingerprints','key_modes','default']) and all(v==0o600 for v in now['key_modes'].values())
 for _ in range(60):
  try:
   run(['ip','netns','exec','vpn01-b','python3',code,'--config',B/'b.json','health']);run(['python3',code,'--config',B/'a.json','health']);break
  except RuntimeError:time.sleep(2)
 else:raise RuntimeError('LAB_POST_BOOT_TUNNEL_FAILED')
 # Observe the actual unmodified 120-second OnBoot/60-second health timer.
 timer={};service={}
 for _ in range(36):
  timer=dict(x.split('=',1) for x in run(['systemctl','show','infra-vpn-health.timer','-p','LastTriggerUSec','-p','ActiveState']).decode().splitlines());service=dict(x.split('=',1) for x in run(['systemctl','show','infra-vpn-health.service','-p','Result','-p','ExecMainStatus','-p','ExecMainStartTimestamp']).decode().splitlines())
  trigger=int(run(['busctl','get-property','org.freedesktop.systemd1','/org/freedesktop/systemd1/unit/infra_2dvpn_2dhealth_2etimer','org.freedesktop.systemd1.Timer','LastTriggerUSec']).decode().split()[1]);started=int(run(['busctl','get-property','org.freedesktop.systemd1','/org/freedesktop/systemd1/unit/infra_2dvpn_2dhealth_2eservice','org.freedesktop.systemd1.Service','ExecMainStartTimestamp']).decode().split()[1])
  if trigger>0 and started>=trigger and service.get('Result')=='success' and service.get('ExecMainStatus')=='0':break
  time.sleep(5)
 assert trigger>0 and started>=trigger and service.get('Result')=='success' and service.get('ExecMainStatus')=='0'
 out={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'real_vm_reboot_observed':True,'production_reboot_observed':False,'public_key_identity_preserved':True,'profiles_and_modes_preserved':True,'default_route_preserved':True,'both_peers_health':True,'actual_health_timer':timer,'actual_health_service':service,'lab_only_underlay_units':True}
 (R/'evidence/post-reboot.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
else:raise RuntimeError('INVALID_LAB_ACTION')
