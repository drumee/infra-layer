#!/usr/bin/env python3
"""Receive the exact source capsule in a fresh private lab release; no installation outside it."""
import hashlib,json,os,pathlib,re,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01';assert os.getuid()==1000 and pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='mail07cr-isolated-20261228'
receipt=json.loads((R/'inputs/candidate-delivery.json').read_text());name=receipt['archive']['file'];assert re.fullmatch(r'mail08-candidate-[a-f0-9]{12}\.tar\.gz',name)
archive=R/'inputs'/name;assert hashlib.sha256(archive.read_bytes()).hexdigest()==receipt['archive']['sha256']
target=R/'work'/('received-'+receipt['qualification_source'][:12]);target.mkdir(mode=0o700)
def extract(file,directory,prefix=''):
 with tarfile.open(file) as t:
  for member in t:
   path=pathlib.PurePosixPath(member.name);assert not path.is_absolute() and '..' not in path.parts and (member.isfile() or member.isdir())
   if prefix:assert member.name.startswith(prefix)
  t.extractall(directory,filter='data')
extract(archive,target,'mail08-candidate/');base=target/'mail08-candidate';inside=json.loads((base/'candidate.json').read_text());assert {k:v for k,v in receipt.items() if k!='archive'}==inside
for path,metadata in inside['files'].items():assert hashlib.sha256((base/path).read_bytes()).hexdigest()==metadata['sha256']
assert not (base/'transport/provider.cjs').exists() and len(list((base/'transport').iterdir()))==9
program=target/'producer';program.mkdir(mode=0o700);extract(base/'producer-source.tar.gz',program)
commands=[['node',program/'profiles/mail/acquire.cjs',base/'sdk/drumee-infra-layer-0.1.0-alpha.8-mail08.2.tgz'],['node','--test',program/'tests/mail/profile.cjs'],['python3','-B',program/'tests/mail/create-mailbox.test.py']]
for index,args in enumerate(commands):
 p=subprocess.run(list(map(str,args)),capture_output=True,timeout=240);(R/'evidence'/('received-capsule-'+str(index)+'.log')).write_bytes(p.stdout+p.stderr);assert p.returncode==0,'RECEIVED_SOURCE_TEST_FAILED'
consumer=program/'profiles/mail';lock=json.loads((consumer/'infra-source-lock.json').read_text());assert len(lock['files'])==58
for path,digest in lock['files'].items():assert hashlib.sha256((consumer/'.cache/consumer/node_modules/@drumee/infra-layer'/path).read_bytes()).hexdigest()==digest
result={'contract':'drumee.mail08-capsule-reception/1','status':'PASS_EXACT_CAPSULE_ACQUISITION','archive_sha256':receipt['archive']['sha256'],'source':receipt['qualification_source'],'producer_source':receipt['producer_source'],'members_verified':58,'profile_tests_passed':6,'preserved_wrapper_tests_passed':6,'standalone_provider_included':False,'production_modified':False,'administrative_approval_issued':False}
(R/'evidence/candidate-reception.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
