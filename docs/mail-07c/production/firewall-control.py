#!/usr/bin/python3
import subprocess,json,pathlib,sys,ipaddress,re
MODE=sys.argv[1]
comment='MAIL-07B:infra-mail-pilot:public-v4'
def nft(args,check=True,input=None):
 x=subprocess.run(['/usr/sbin/nft',*args],input=input,capture_output=True,text=True)
 if check and x.returncode:raise RuntimeError(x.stderr)
 return x
j=json.loads(nft(['-j','list','chain','inet','oxymot_guard','input']).stdout)['nftables']
chain=next(x['chain'] for x in j if 'chain' in x)
assert chain.get('hook')=='input' and chain.get('policy')=='drop','Host guard contract changed'
private_comment='MAIL-07C:infra-mail-pilot:oxymot-private'
private_owned=[x['rule'] for x in j if x.get('rule',{}).get('comment')==private_comment]
assert len(private_owned)<=1,'Ambiguous private input ownership'
owned=[x['rule'] for x in j if x.get('rule',{}).get('comment')==comment]
assert len(owned)<=1,'Ambiguous input ownership'
x=nft(['-j','list','table','inet','infra_mail_pilot'],False)
exists=x.returncode==0
if exists:
 table=next(v['table'] for v in json.loads(x.stdout)['nftables'] if 'table' in v)
 assert table.get('comment')=='MAIL-07B owned pilot rules','Foreign table'
if MODE=='start':
 rules=pathlib.Path('/etc/infra-mail-pilot/firewall.nft').read_text()
 prefix=('delete table inet infra_mail_pilot\n' if exists else '')
 if owned:prefix+='delete rule inet oxymot_guard input handle '+str(owned[0]['handle'])+'\n'
 private_file=pathlib.Path('/etc/infra-mail-pilot/private-oxymot.json')
 if private_owned:prefix+='delete rule inet oxymot_guard input handle '+str(private_owned[0]['handle'])+'\n'
 if private_file.exists():
  st=private_file.lstat();assert private_file.is_file() and not private_file.is_symlink() and st.st_uid==0 and st.st_mode&0o077==0
  cfg=json.loads(private_file.read_text());assert set(cfg)=={'bridge','source','listen','port'}
  assert re.fullmatch(r'br-[a-f0-9]{12}',cfg['bridge']) and cfg['port']==1587
  assert all(ipaddress.IPv4Address(cfg[k]).is_private for k in ['source','listen'])
  rules+='add rule inet infra_mail_pilot input ip daddr '+cfg['listen']+' tcp dport 1587 ip saddr != '+cfg['source']+' drop\n'
  rules+='add rule inet oxymot_guard input iifname "'+cfg['bridge']+'" ip saddr '+cfg['source']+' ip daddr '+cfg['listen']+' tcp dport 1587 accept comment "'+private_comment+'"\n'
 tx=prefix+rules
 nft(['-c','-f','-'],input=tx);nft(['-f','-'],input=tx)
elif MODE=='stop':
 # Fail closed while publications might still exist; rollback removes table only after owned containers stop.
 tx=''
 if exists:tx+='insert rule inet infra_mail_pilot forward iifname "ens3" ip daddr 10.77.7.0/24 drop comment "MAIL-07B stopped fence"\n'
 if owned:tx+='delete rule inet oxymot_guard input handle '+str(owned[0]['handle'])+'\n'
 if private_owned:tx+='delete rule inet oxymot_guard input handle '+str(private_owned[0]['handle'])+'\n'
 if tx:nft(['-f','-'],input=tx)
else:raise RuntimeError('Invalid operation')
print(json.dumps({'firewall':MODE,'owned_only':True}))
