#!/usr/bin/python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Native point-to-point WireGuard. No application/service lifecycle actions."""
import argparse,base64,fcntl,hashlib,ipaddress,json,os,pathlib,re,stat,subprocess,sys,time
os.umask(0o077)
def fail(code):raise RuntimeError(code)
def command(args,input=None,ok=True):
 p=subprocess.run(args,input=input,capture_output=True,timeout=30)
 if ok and p.returncode:fail('VPN_COMMAND_FAILED:'+args[0])
 return p
def safe(path,directory=False):
 p=pathlib.Path(path)
 if not p.is_absolute() or '..' in p.parts:fail('VPN_PATH_INVALID')
 for x in [*reversed(p.parents),p]:
  if x.is_symlink():fail('VPN_SYMLINK_REFUSED')
  s=x.stat()
  # /tmp is usable only inside isolated tests; production uses /etc and /var.
  if s.st_uid!=0 or s.st_mode&0o022 and not (s.st_mode&stat.S_ISVTX and x!=p):fail('VPN_PATH_UNSAFE')
 if directory and not p.is_dir():fail('VPN_DIRECTORY_REQUIRED')
 return p
def read(path):
 p=safe(path);s=p.stat()
 if not p.is_file() or s.st_nlink!=1:fail('VPN_REGULAR_SINGLE_LINK_REQUIRED')
 return p.read_bytes()
def atomic(path,b,mode=0o600):
 p=pathlib.Path(path);safe(p.parent,True)
 if p.exists() or p.is_symlink():safe(p)
 tmp=p.with_name(p.name+'.new-'+str(os.getpid()));fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:
  with os.fdopen(fd,'wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  os.replace(tmp,p);d=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY);os.fsync(d);os.close(d)
 finally:
  if tmp.exists():tmp.unlink()
def config(path,keygen=False):
 c=json.loads(read(path));required={'contract','interface','role','address','peer_address','public_interface','public_address','peer_public_address','listen_port','peer_port','endpoint','peer_public_key','private_key_file','state_directory','ingress_anchor','keepalive'}
 if set(c)-{'smtp_flow'}!=required or c['contract']!='infra-vpn/1':fail('VPN_SCHEMA_INVALID')
 for k in ['interface','public_interface']:
  if not re.fullmatch('[a-zA-Z0-9_-]{1,15}',c[k]):fail('VPN_INTERFACE_INVALID')
 for k in ['address','peer_address']:
  n=ipaddress.ip_interface(c[k])
  if n.version!=4 or n.network.prefixlen!=32 or not n.ip.is_private or n.ip.is_loopback or n.ip.is_multicast or n.ip.is_unspecified:fail('VPN_EXACT_PRIVATE_IPV4_REQUIRED')
 if c['address']==c['peer_address']:fail('VPN_DISTINCT_PEERS_REQUIRED')
 for k in ['public_address','peer_public_address']:ipaddress.IPv4Address(c[k])
 for k in ['listen_port','peer_port']:
  if type(c[k]) is not int or not 1024<=c[k]<=65535:fail('VPN_PORT_INVALID')
 if c['role'] not in ['listener','initiator']:fail('VPN_ROLE_INVALID')
 if c['endpoint']!=(None if c['role']=='listener' else c['peer_public_address']+':'+str(c['peer_port'])):fail('VPN_ENDPOINT_INVALID')
 if c['keepalive'] not in [0,25] or (c['role']=='listener' and c['keepalive']):fail('VPN_KEEPALIVE_REQUIRES_REVIEW')
 flow=c.get('smtp_flow')
 if flow is not None:
  expected_flow={'contract','owner_uid','port'} | ({'backend_address','backend_interface'} if c['role']=='listener' else set())
  if set(flow)!=expected_flow or flow['contract']!='infra-vpn.smtp-flow/1' or type(flow['owner_uid']) is not int or not 100<=flow['owner_uid']<=65534 or type(flow['port']) is not int or flow['port']!=1588:fail('VPN_SMTP_FLOW_INVALID')
  if c['role']=='listener':
   a=ipaddress.ip_address(flow['backend_address'])
   if a.version!=4 or not a.is_private or a.is_loopback or a.is_unspecified or str(a) in [c['address'].split('/')[0],c['peer_address'].split('/')[0]] or not re.fullmatch('[a-zA-Z0-9_-]{1,15}',flow['backend_interface']):fail('VPN_SMTP_BACKEND_INVALID')
 a=c['ingress_anchor']
 if a is not None and (set(a)!={'family','table','chain'} or a['family']!='inet' or any(not re.fullmatch('[a-zA-Z0-9_]{1,32}',a[k]) for k in ['table','chain'])):fail('VPN_ANCHOR_INVALID')
 if not keygen:
  try:assert len(base64.b64decode(c['peer_public_key'],validate=True))==32
  except Exception:fail('VPN_PEER_KEY_INVALID')
 safe(c['state_directory'],True);safe(pathlib.Path(c['private_key_file']).parent,True)
 return c
def private(c):
 p=safe(c['private_key_file']);s=p.stat()
 if stat.S_IMODE(s.st_mode)!=0o600:fail('VPN_PRIVATE_KEY_PERMISSIONS')
 b=read(p)
 try:assert len(base64.b64decode(b.strip(),validate=True))==32
 except Exception:fail('VPN_PRIVATE_KEY_INVALID')
 return p
def exists(c):return command(['ip','link','show','dev',c['interface']],ok=False).returncode==0
def nft_rules(c):
 i=c['interface'];local=c['address'].split('/')[0];peer=c['peer_address'].split('/')[0];pub=c['public_interface'];src=c['peer_public_address'];dst=c['public_address'];port=c['listen_port'];sport=c['peer_port']
 transport=f'iifname "{pub}" ip saddr {src} ip daddr {dst} udp sport {sport} udp dport {port}'
 if c['role']=='initiator':transport+=' ct state established'
 flow=c.get('smtp_flow');allow_in=allow_out=owner_drop=backend_allow=transport_out=''
 if flow:
  transport_out=f'oifname \"{pub}\" ip saddr {dst} ip daddr {src} udp sport {c["listen_port"]} udp dport {c["peer_port"]} counter accept'
  uid=flow['owner_uid'];tcp_port=flow['port'];owner_drop=f'meta skuid {uid} counter drop'
  if c['role']=='listener':backend_allow=f'oifname \"{flow["backend_interface"]}\" ip daddr {flow["backend_address"]} meta skuid {uid} tcp dport 587 ct state {{ new, established }} counter accept'
  if c['role']=='initiator':
   allow_in=f'iifname \"{i}\" ip saddr {peer} ip daddr {local} tcp sport {tcp_port} ct state established counter accept'
   allow_out=f'oifname \"{i}\" ip saddr {local} ip daddr {peer} meta skuid {uid} tcp dport {tcp_port} ct state {{ new, established }} counter accept'
  else:
   allow_in=f'iifname \"{i}\" ip saddr {peer} ip daddr {local} tcp dport {tcp_port} ct state {{ new, established }} counter accept'
   allow_out=f'oifname \"{i}\" ip saddr {local} ip daddr {peer} meta skuid {uid} tcp sport {tcp_port} ct state established counter accept'
 output_priority=-150 if flow else -200  # TCP state must be evaluated after OUTPUT conntrack (-200).
 rules=f'''table inet infra_vpn {{
 comment "infra-vpn/1"
 chain input {{
  type filter hook input priority -200; policy accept;
  {transport} counter accept
  udp dport {port} counter drop
  iifname != "{i}" ip saddr {peer} counter drop
  iifname != "{i}" ip daddr {local} counter drop
  iifname "{i}" ip saddr {peer} ip daddr {local} ip protocol icmp icmp type {{ echo-request, echo-reply, destination-unreachable, time-exceeded, parameter-problem }} limit rate 10/second burst 20 packets counter accept
  {allow_in}
  iifname "{i}" counter drop
 }}
 chain output {{
  type filter hook output priority {output_priority}; policy accept;
  oifname "{i}" ip saddr {local} ip daddr {peer} ip protocol icmp icmp type {{ echo-request, echo-reply, destination-unreachable, time-exceeded, parameter-problem }} counter accept
  {allow_out}
  {backend_allow}
  {transport_out}
  {owner_drop}
  oifname "{i}" counter drop
  ip daddr {peer} counter drop
  ip saddr {local} counter drop
 }}
 chain forward {{
  type filter hook forward priority -200; policy accept;
  iifname "{i}" counter drop
  oifname "{i}" counter drop
  ip daddr {peer} counter drop
  ip saddr {peer} counter drop
 }}
}}
'''
 return rules,transport
def ownership(c):
 p=pathlib.Path(c['state_directory'])/'firewall-owner.json';fields={k:c[k] for k in c if k not in ['peer_public_key','private_key_file','state_directory']};h=hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()
 if p.exists() and json.loads(read(p))!={'contract':'infra-vpn/1','policy_sha256':h}:fail('VPN_POLICY_CHANGE_REQUIRES_REVIEW')
 return p,{'contract':'infra-vpn/1','policy_sha256':h}
def firewall_digest():
 data=json.loads(command(['nft','-j','list','table','inet','infra_vpn']).stdout)
 def clean(v):
  if isinstance(v,list):return [clean(x) for x in v]
  if isinstance(v,dict):return {k:({} if k=='counter' else clean(x)) for k,x in v.items() if k not in ['handle','metainfo','packets','bytes']}
  return v
 return hashlib.sha256(json.dumps(clean(data),sort_keys=True).encode()).hexdigest()
def verify_firewall(c):
 p,_=ownership(c)
 if not p.exists():fail('VPN_FIREWALL_REQUIRED')
 expected=json.loads(read(pathlib.Path(c['state_directory'])/'firewall-digest.json'))
 if firewall_digest()!=expected['sha256']:fail('VPN_FIREWALL_DRIFT')
def firewall(c,up):
 p,owner=ownership(c);listing=command(['nft','-j','list','table','inet','infra_vpn'],ok=False);present=listing.returncode==0
 if present and (not p.exists() or not any(x.get('table',{}).get('comment')=='infra-vpn/1' for x in json.loads(listing.stdout)['nftables'])):fail('VPN_FOREIGN_TABLE_REFUSED')
 if not up and exists(c):fail('VPN_STOP_TUNNEL_FIRST')
 rules,transport=nft_rules(c);batch='delete table inet infra_vpn\n' if present else '';anchor=c['ingress_anchor'];mark='INFRA-VPN-01:'+c['interface']+':transport'
 if anchor:
  existing=json.loads(command(['nft','-j','list','chain',anchor['family'],anchor['table'],anchor['chain']]).stdout)
  for x in existing['nftables']:
   r=x.get('rule',{})
   if r.get('comment') in [mark,'KA-BLOG-01IR:'+c['interface']+':smtp'] and not p.exists():fail('VPN_FOREIGN_ANCHOR_REFUSED')
   if r.get('comment') in [mark,'KA-BLOG-01IR:'+c['interface']+':smtp']:batch+=f'delete rule {anchor["family"]} {anchor["table"]} {anchor["chain"]} handle {int(r["handle"])}\n'
 if up:
  batch+=rules
  if anchor:batch+=f'insert rule {anchor["family"]} {anchor["table"]} {anchor["chain"]} {transport} counter accept comment "{mark}"\n'
  if anchor and c.get('smtp_flow') and c['role']=='listener':
   batch+=f'insert rule {anchor["family"]} {anchor["table"]} {anchor["chain"]} iifname "{c["interface"]}" ip saddr {c["peer_address"].split("/")[0]} ip daddr {c["address"].split("/")[0]} tcp dport 1588 counter accept comment "KA-BLOG-01IR:{c["interface"]}:smtp"\n'
  # The root-owned intent precedes the atomic nft batch, allowing safe retry.
  atomic(p,json.dumps(owner).encode()+b'\n')
 if batch:
  command(['nft','--check','-f','-'],batch.encode());command(['nft','-f','-'],batch.encode())
 digest=pathlib.Path(c['state_directory'])/'firewall-digest.json'
 if up:atomic(digest,json.dumps({'sha256':firewall_digest()}).encode()+b'\n')
 elif digest.exists():digest.unlink()
 if not up and p.exists():p.unlink()
def up(c):
 verify_firewall(c)
 if exists(c):fail('VPN_INTERFACE_EXISTS')
 key=private(c);interface=c['interface'];peer=c['peer_address'].split('/')[0]
 # Refuse a peer routed through an existing local/Docker route. Only a default
 # route may precede the newly approved exact host route.
 routes=json.loads(command(['ip','-j','-4','route','show','table','all']).stdout)
 for r in routes:
  if r.get('dst','default')!='default' and 'dst' in r:
   try:
    if any(ipaddress.IPv4Address(x.split('/')[0]) in ipaddress.ip_network(r['dst'],strict=False) for x in [c['address'],c['peer_address']]):fail('VPN_ROUTE_CONFLICT')
   except ValueError:pass
 command(['ip','link','add','dev',interface,'type','wireguard'])
 try:
  args=['wg','set',interface,'listen-port',str(c['listen_port']),'private-key',str(key),'peer',c['peer_public_key'],'allowed-ips',c['peer_address'],'persistent-keepalive',str(c['keepalive'])]
  if c['endpoint']:args+=['endpoint',c['endpoint']]
  command(args);command(['ip','address','add',c['address'],'dev',interface]);command(['ip','link','set','dev',interface,'mtu','1420','up']);command(['ip','route','add',c['peer_address'],'dev',interface,'src',c['address'].split('/')[0],'proto','static'])
 except BaseException:
  command(['ip','link','delete','dev',interface],ok=False);raise
def down(c):
 if not exists(c):return
 if command(['wg','show',c['interface'],'public-key'],ok=False).returncode:fail('VPN_FOREIGN_INTERFACE_REFUSED')
 actual=command(['wg','show',c['interface'],'public-key']).stdout.strip();expected=command(['wg','pubkey'],read(private(c))).stdout.strip()
 if actual!=expected:fail('VPN_FOREIGN_INTERFACE_REFUSED')
 command(['ip','link','delete','dev',c['interface']])
def main():
 a=argparse.ArgumentParser();a.add_argument('--config',default='/etc/infra-vpn/peer.json');a.add_argument('action',choices=['keygen','firewall-up','firewall-down','up','down','health','rules']);p=a.parse_args()
 if os.getuid()!=0:fail('VPN_ROOT_REQUIRED')
 c=config(p.config,p.action=='keygen')
 lockpath=pathlib.Path(c['state_directory'])/'operation.lock'
 fd=os.open(lockpath,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
 if os.fstat(fd).st_uid!=0 or stat.S_IMODE(os.fstat(fd).st_mode)!=0o600:fail('VPN_LOCK_UNSAFE')
 fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 if p.action=='keygen':
  f=pathlib.Path(c['private_key_file'])
  if f.exists() or f.is_symlink():fail('VPN_KEY_EXISTS')
  atomic(f,command(['wg','genkey']).stdout);pub=command(['wg','pubkey'],read(private(c))).stdout;atomic(f.with_suffix('.pub'),pub)
  print(json.dumps({'public_key':pub.decode().strip(),'public_key_sha256':hashlib.sha256(base64.b64decode(pub)).hexdigest()}));return
 if p.action=='rules':print(nft_rules(c)[0]);return
 if p.action.startswith('firewall-'):firewall(c,p.action=='firewall-up')
 elif p.action=='up':up(c)
 elif p.action=='down':down(c)
 elif p.action=='health':
  private(c);verify_firewall(c);command(['ping','-n','-I',c['interface'],'-c','1','-W','2',c['peer_address'].split('/')[0]])
  allowed=command(['wg','show',c['interface'],'allowed-ips']).stdout.decode().split()
  if allowed!=[c['peer_public_key'],c['peer_address']]:fail('VPN_ALLOWED_IPS_DRIFT')
  lines=command(['wg','show',c['interface'],'latest-handshakes']).stdout.decode().splitlines();ts=[int(x.split()[1]) for x in lines];assert len(ts)==1 and 0<time.time()-ts[0]<180
 print(json.dumps({'ok':True,'action':p.action,'interface':c['interface']}))
if __name__=='__main__':
 try:main()
 except Exception as e:print(json.dumps({'ok':False,'code':str(e) if isinstance(e,RuntimeError) else type(e).__name__}));sys.exit(1)
