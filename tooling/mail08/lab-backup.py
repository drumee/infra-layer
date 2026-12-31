#!/usr/bin/env python3
"""Capture the real cold checkpoint, encrypt for an off-VM laboratory custodian."""
import importlib.util,pathlib,sys
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
historical='--historical' in sys.argv;program=L if historical else P;name='historical' if historical else 'postrestore' if '--post-restore' in sys.argv else 'multidomain';archive=PRIVATE/(name+'-checkpoint')
if '--continue-captured' in sys.argv:
 assert json.loads((B/'service/recovery-fence.json').read_text())['phase']=='captured'
 assert not run(['docker','ps','-q','--filter','label=com.docker.compose.project=mail08-authority']).stdout.strip()
 assert (PRIVATE/(name+'.tar.gpg')).is_file() and (archive/'manifest.json').is_file()
 save(name+'-checkpoint.json',{'status':'CAPTURED_ENCRYPTED_SOURCE_HELD_FOR_REPLACEMENT','manifest_sha256':hashlib.sha256((archive/'manifest.json').read_bytes()).hexdigest(),'source_fenced':True,'restoration_qualified':False})
 print('PASS preserved encrypted capture; source stays fenced for explicit replacement restoration');raise SystemExit(0)
def checkpoint(operation,more):
 result=run(['python3','-I',program/'profiles/mail/admin/checkpoint.py',operation,'--config',C,'--execute',*more]);value=json.loads(result.stdout)
 if not value['ok']:raise RuntimeError('CHECKPOINT_REFUSED '+value['code'])
 return value['data']
assert status(old=historical)['ok']
value=checkpoint('backup',['--archive',archive]);digest=value['manifest_sha256']
home=PRIVATE/'gpg-public';home.mkdir(mode=0o700,exist_ok=True)
run(['gpg','--homedir',home,'--batch','--import',G/'custodian.asc'])
keys=run(['gpg','--homedir',home,'--batch','--with-colons','--list-keys']).stdout.decode().splitlines();fingerprints=[line.split(':')[9] for line in keys if line.startswith('fpr:')];assert len(fingerprints)==1
clear=PRIVATE/(name+'-checkpoint.tar');run(['tar','-cf',clear,'-C',archive,'manifest.json','payload.tar'])
run(['gpg','--homedir',home,'--batch','--trust-model','always','--recipient',fingerprints[0],'--output',PRIVATE/(name+'.tar.gpg'),'--encrypt',clear])
checkpoint('recovery-resume-source',['--archive',archive,'--manifest-sha256',digest])
run(['node',program/'profiles/mail/lifecycle.cjs','start','--config',C,'--execute'])
save(name+'-checkpoint.json',{'status':'CAPTURED_ENCRYPTED_SOURCE_RESUMED','manifest_sha256':digest,'capture':value,'restoration_qualified':False})
print('PASS '+name+' capture/encryption/native source resume; off-server integrity is checked by outer driver',flush=True)
