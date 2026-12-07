#!/usr/bin/python3
import subprocess,json,pathlib,sys
MODE=sys.argv[1]
comment='MAIL-07B:infra-mail-pilot:public-v4'
def nft(args,check=True,input=None):
 x=subprocess.run(['/usr/sbin/nft',*args],input=input,capture_output=True,text=True)
 if check and x.returncode:raise RuntimeError(x.stderr)
 return x
j=json.loads(nft(['-j','list','chain','inet','oxymot_guard','input']).stdout)['nftables']
chain=next(x['chain'] for x in j if 'chain' in x)
assert chain.get('hook')=='input' and chain.get('policy')=='drop','Host guard contract changed'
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
 tx=prefix+rules
 nft(['-c','-f','-'],input=tx);nft(['-f','-'],input=tx)
elif MODE=='stop':
 # Fail closed while publications might still exist; rollback removes table only after owned containers stop.
 tx=''
 if exists:tx+='insert rule inet infra_mail_pilot forward iifname "ens3" ip daddr 10.77.7.0/24 drop comment "MAIL-07B stopped fence"\n'
 if owned:tx+='delete rule inet oxymot_guard input handle '+str(owned[0]['handle'])+'\n'
 if tx:nft(['-f','-'],input=tx)
else:raise RuntimeError('Invalid operation')
print(json.dumps({'firewall':MODE,'owned_only':True}))
