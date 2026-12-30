#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""External HTTP/SMTP/IMAPS/DNS observations; no AUTH, DATA or configuration writes."""
import argparse,datetime,hashlib,imaplib,json,os,pathlib,smtplib,socket,ssl,subprocess,urllib.request
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/INFRA-VPN-01/candidate-20261228-01';assert socket.gethostname()=='testbox'
p=argparse.ArgumentParser();p.add_argument('--phase',required=True);a=p.parse_args();assert a.phase in ['preparation','after-isolation']
x={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':a.phase,'messages_sent':0,'smtp_auth_attempts':0,'dns':{}};ctx=ssl.create_default_context()
try:
 with urllib.request.urlopen('https://oxymot.fr/',timeout=20) as response:x['http']={'status':response.status,'final_url':response.url}
except Exception as e:x['http']={'error':type(e).__name__}
try:
 with smtplib.SMTP('mail.oxymot.fr',587,timeout=20) as s:
  ehlo,msg=s.ehlo();start=s.starttls(context=ctx)[0];again=s.ehlo()[0];cert=s.sock.getpeercert(binary_form=True);x['smtp']={'ehlo':ehlo,'ehlo_name':msg.decode().splitlines()[0],'starttls':start,'ehlo_after_tls':again,'tls':s.sock.version(),'certificate_validation':True,'peer_certificate_sha256':hashlib.sha256(cert).hexdigest()}
except Exception as e:x['smtp']={'error':type(e).__name__}
try:
 s=imaplib.IMAP4_SSL('mail.oxymot.fr',993,ssl_context=ctx,timeout=20);x['imaps']={'tls':s.sock.version(),'certificate_validation':True,'unauthenticated_noop':s.noop()[0],'peer_certificate_sha256':hashlib.sha256(s.sock.getpeercert(binary_form=True)).hexdigest()};s.logout()
except Exception as e:x['imaps']={'error':type(e).__name__}
for name,kind in [('mail.oxymot.fr','A'),('mail.oxymot.fr','AAAA'),('oxymot.fr','A'),('oxymot.fr','MX'),('oxymot.fr','TXT'),('_dmarc.oxymot.fr','TXT'),('pilot.oxymot.fr','MX'),('pilot.oxymot.fr','TXT'),('prod20261208._domainkey.oxymot.fr','TXT'),('pilot20261205._domainkey.pilot.oxymot.fr','TXT')]:
 z=subprocess.run(['dig','+short','+time=5','+tries=1',name,kind],capture_output=True,timeout=10);b=z.stdout;x['dns'][name+' '+kind]={'exit':z.returncode,'sha256':hashlib.sha256(b).hexdigest(),'answers':b.decode().splitlines()}
try:x['ptr']=socket.gethostbyaddr('15.235.100.230')[0]
except Exception as e:x['ptr_error']=type(e).__name__
x['sites']={}
for url in ['https://oxymot.fr/','https://oxymot.fr/blog/','https://somanos.com/','https://somanos.com/blog/']:
 try:
  with urllib.request.urlopen(url,timeout=20) as response:x['sites'][url]={'status':response.status,'final_url':response.url}
 except Exception as e:x['sites'][url]={'error':type(e).__name__}
file=r/'evidence'/(a.phase+'.json');file.parent.mkdir(exist_ok=True,mode=0o700);file.write_text(json.dumps(x,indent=2)+'\n');file.chmod(0o600)
ok=x.get('http',{}).get('status')==200 and x.get('smtp',{}).get('ehlo')==250 and x.get('smtp',{}).get('starttls')==220 and x.get('imaps',{}).get('unauthenticated_noop')=='OK';print(json.dumps({'at':x['at'],'phase':a.phase,'http':x['http'],'smtp':x['smtp'],'imaps':x['imaps'],'ptr':x.get('ptr'),'messages_sent':0,'smtp_auth_attempts':0,'pass':ok},indent=2));raise SystemExit(0 if ok else 1)
