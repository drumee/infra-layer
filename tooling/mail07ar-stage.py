"""Freeze a distinct candidate/support snapshot; never overwrite a prior stage."""
import base64,hashlib,json,os,pathlib,re,subprocess,sys,tarfile
os.umask(0o077)
repo=pathlib.Path(__file__).resolve().parents[1]
root=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);name=sys.argv[1]
if root!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205' or not re.fullmatch('[a-z0-9-]{1,32}',name):raise RuntimeError('STAGE_ARGUMENT_INVALID')
stage=root/'evidence'/name;stage.mkdir(mode=0o700)
subprocess.run(['npm','pack','--ignore-scripts','--pack-destination',str(stage)],cwd=repo,check=True,stdout=subprocess.DEVNULL)
archive=next(stage.glob('*.tgz'));archive.chmod(0o600);data=archive.read_bytes()
with tarfile.open(archive) as source:members={m.name.removeprefix('package/'):hashlib.sha256(source.extractfile(m).read()).hexdigest() for m in source if m.isfile()}
deb=pathlib.Path('/home/somanos/artifacts/oxymot/mail-07/internal-relay-20261124/work/debian')
lock=deb/'profiles/mail/infra-source-lock.json';receipt=json.loads(lock.read_text());receipt.update(version=json.loads((repo/'package.json').read_text())['version'],revision='MAIL-07AR-working-tree',sha256=hashlib.sha256(data).hexdigest(),integrity='sha512-'+base64.b64encode(hashlib.sha512(data).digest()).decode(),files=members);lock.write_text(json.dumps(receipt,indent=2)+'\n')
files=subprocess.check_output(['git','ls-files','-z'],cwd=deb).decode().split('\0')+['profiles/mail/professional-activation.cjs','profiles/mail/admin/maintenance.py','profiles/mail/admin/maintenance.cjs']
with tarfile.open(stage/'debian-source.tar.gz','w:gz') as target:
    for file in sorted(set(files)):
        if file and (deb/file).exists():target.add(deb/file,arcname=file,recursive=False)
with tarfile.open(stage/'support.tar.gz','w:gz') as target:
    for directory in ['test/mail-service','docs/mail-01']:
        for file in sorted((repo/directory).rglob('*')):
            if file.is_file() and '__pycache__' not in file.parts:target.add(file,arcname=str(file.relative_to(repo)),recursive=False)
    target.add(repo/'tooling/mail07ar-professional.py',arcname='tooling/mail07ar-professional.py')
receipt={'stage':name,'archive_sha256':hashlib.sha256(data).hexdigest(),'archive':archive.name,'files':members,'support_sha256':hashlib.sha256((stage/'support.tar.gz').read_bytes()).hexdigest(),'debian_source_sha256':hashlib.sha256((stage/'debian-source.tar.gz').read_bytes()).hexdigest()}
(stage/'stage.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='files'}))
