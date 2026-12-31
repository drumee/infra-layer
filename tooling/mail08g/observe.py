#!/usr/bin/env python3
"""Read-only external HTTP/TLS/DNS and real copy-timer observations; never AUTH/DATA."""
import datetime,hashlib,imaplib,json,os,pathlib,smtplib,ssl,subprocess,urllib.request
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08G/preparation-20261231-01';assert os.uname().nodename=='testbox' and R.is_dir();v={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'production_modified':False,'auth_or_data_commands_sent':False}
ctx=ssl.create_default_context()
with smtplib.SMTP('mail.oxymot.fr',587,timeout=15) as s:
 a=s.ehlo()[0];b=s.starttls(context=ctx)[0];c=s.ehlo()[0];noop=s.noop()[0];v['smtp']={'ehlo':a,'starttls':b,'ehlo_after_tls':c,'noop':noop,'tls':s.sock.version(),'certificate_validated':True,'certificate_sha256':hashlib.sha256(s.sock.getpeercert(binary_form=True)).hexdigest()};assert (a,b,c,noop)==(250,220,250,250)
with imaplib.IMAP4_SSL('mail.oxymot.fr',993,ssl_context=ctx,timeout=15) as i:
 result=i.noop()[0];v['imaps']={'noop':result,'tls':i.sock.version(),'certificate_validated':True,'certificate_sha256':hashlib.sha256(i.sock.getpeercert(binary_form=True)).hexdigest()};assert result=='OK'
v['sites']={}
for url in ['https://oxymot.fr/','https://oxymot.fr/blog/','https://somanos.com/','https://somanos.com/blog/']:
 try:
  with urllib.request.urlopen(urllib.request.Request(url,method='HEAD'),timeout=20) as r:v['sites'][url]={'status':r.status,'final_url':r.url}
 except Exception as e:v['sites'][url]={'error':type(e).__name__}
v['dns']={}
for name,kind in [('somanos.com','MX'),('somanos.com','TXT'),('_dmarc.somanos.com','TXT'),('apps2027a._domainkey.somanos.com','TXT'),('mail.oxymot.fr','A'),('mail.oxymot.fr','AAAA'),('230.100.235.15.in-addr.arpa','PTR')]:
 p=subprocess.run(['dig','+noall','+answer',name,kind],capture_output=True,timeout=15);v['dns'][name+' '+kind]=p.stdout.decode().strip()
v['copy_units']={}
for unit in ['infra-mail-production-pull.timer','infra-mail-production-pull.service']:
 props=['ActiveState','Result','ExecMainStatus','ExecMainStartTimestamp','ExecMainExitTimestamp','LastTriggerUSec','NextElapseUSecRealtime','InvocationID','UnitFileState'];p=subprocess.check_output(['systemctl','show',unit,*['--property='+x for x in props]]).decode();v['copy_units'][unit]=dict(x.split('=',1) for x in p.splitlines() if '=' in x)
v['copy_receipt']=json.loads((pathlib.Path.home()/'backups/infra-layer/mail-production/last-success.json').read_text());(R/'evidence/external-dns-and-copy.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({'smtp':v['smtp'],'imaps':v['imaps'],'sites':v['sites'],'copy_units':v['copy_units']}))
