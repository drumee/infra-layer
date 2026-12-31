#!/usr/bin/env python3
"""Verify the accepted bytes and stage a non-active independent release on testbox."""
import hashlib,io,json,os,pathlib,subprocess,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08G/preparation-20261231-01';assert os.uname().nodename=='testbox' and R.is_dir()
source=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01/inputs';name='mail08-candidate-68aff9b0e893.tar.gz';data=(source/name).read_bytes();assert hashlib.sha256(data).hexdigest()=='23b81dca80a68ca9bd153ed741d8b44b67d171094f8e63fb8304795da8af273a'
(R/'inputs'/name).write_bytes(data);base=R/'work/independent-release';base.mkdir(mode=0o700)
with tarfile.open(fileobj=io.BytesIO(data)) as t:
 for m in t:assert m.isfile() and m.name.startswith('mail08-candidate/') and '..' not in pathlib.PurePosixPath(m.name).parts
 t.extractall(base,filter='data')
capsule=base/'mail08-candidate';manifest=json.loads((capsule/'candidate.json').read_text());assert manifest['sdk_source']=='f77b1791c97727a3c8dcaa805107df60d3d98b65' and manifest['producer_source']=='71b5b15a016f65f72376a0f5f1f70c7f0abefe93' and manifest['qualification_source']=='68aff9b0e893091ec9a5c36d5247f66e0035b154'
for path,v in manifest['files'].items():assert hashlib.sha256((capsule/path).read_bytes()).hexdigest()==v['sha256']
sdk=capsule/'sdk/drumee-infra-layer-0.1.0-alpha.8-mail08.2.tgz';assert hashlib.sha256(sdk.read_bytes()).hexdigest()=='220057a2a7df22af217670ac95ae6c5038b0175ee3ba430dc573dce29940f8e1'
program=base/'producer';program.mkdir(mode=0o700)
with tarfile.open(capsule/'producer-source.tar.gz') as t:
 for m in t:assert (m.isfile() or m.isdir()) and not pathlib.PurePosixPath(m.name).is_absolute() and '..' not in pathlib.PurePosixPath(m.name).parts
 t.extractall(program,filter='data')
lock=json.loads((program/'profiles/mail/infra-source-lock.json').read_text());members={}
with tarfile.open(sdk) as t:
 for m in t:assert m.isfile() and m.name.startswith('package/');members[m.name[8:]]=hashlib.sha256(t.extractfile(m).read()).hexdigest()
assert members==lock['files'] and len(members)==58
result={'scope':'MAIL-08G1 off-host staging only','archive_sha256':hashlib.sha256(data).hexdigest(),'sdk_sha256':hashlib.sha256(sdk.read_bytes()).hexdigest(),'capsule_members_checked':len(manifest['files']),'sdk_members_checked':58,'sdk_sha512_matches':lock['integrity']=='sha512-'+__import__('base64').b64encode(hashlib.sha512(sdk.read_bytes()).digest()).decode(),'producer_source':manifest['producer_source'],'staging_path':str(base),'consumer_acquisition_run':False,'production_copy_or_install':False,'production_modified':False};assert result['sdk_sha512_matches']
(R/'evidence/candidate-integrity.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
