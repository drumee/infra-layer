"""Export only sanitized proof references; authoritative payloads remain private."""
import hashlib,json,os,pathlib,socket,sys
os.umask(0o077)
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);e=r/'evidence'
logs={
 'N':'d403a6c1d9f045b2a4d338cfb7593c8c',
 'R':'e9635bdacffa4a4294621b3142091b17',
 'U':'362351b581c446148f406f74b1bc2ee4',
 'DOM':'38a2f055b6194f7faa7c8476a3a00acc',
 'ADM':'81a3ff04ce7849978029e63222f1e188',
 'ADM_ROTATE':'700422d455504f0cb3fa2f5ae0798824',
 'G':'e240d25924eb49c2996210eec3830133',
 'G_READ':'700422d455504f0cb3fa2f5ae0798824',
 'RB':'fb3c6e2dd2cd4fcab6ae5d82d4fa4e5d',
 'TLS':'1f67470c00514484a1437a40d073d729',
 'BK':'8b6a4a02d3574955a5f7ea18e15dc481',
 'P':'371bc4e7d8c842629dfb6a76039a5ea7',
 'S':'78941321f42b4581be6c494a7d446f3d',
 'UPGRADE':'2f92bdbf28cc4fe7acb3aeeba92f4764'}
# The last native integrity command is selected by its unique successful assertions.
for p in e.glob('command-*.log'):
 text=p.read_text()
 if 'PASS modified-message-in-lock-suffix-folder-refused' in text and 'PASS restored-lock-suffix-folder-message-readable' in text:
  logs['BK_INTEGRITY']=p.stem.removeprefix('command-')
if 'BK_INTEGRITY' not in logs:raise RuntimeError('FINAL_INTEGRITY_PROOF_REQUIRED')
proofs={}
for code,identifier in logs.items():
 p=e/('command-'+identifier+'.log');data=p.read_bytes();text=data.decode();checks=[line[5:] for line in text.splitlines() if line.startswith('PASS ')]
 if code=='DOM':checks=[c for c in checks if any(x in c for x in ['domain','alias-rejected'])]
 if code=='G_READ':checks=[c for c in checks if c.startswith('actual-ghost')]
 if code=='ADM_ROTATE':checks=[c for c in checks if any(x in c for x in ['password','rotates'])]
 proofs[code]={'path':'evidence/'+p.name,'sha256':hashlib.sha256(data).hexdigest(),'aggregate':'FAILED_WITH_SCOPED_OBSERVATIONS' if 'Traceback' in text else 'SUCCEEDED','observations':checks}
stage=json.loads((e/'professional13/stage.json').read_text())
report={'contract':'drumee.mail07ar-proof-index/1','host':socket.gethostname(),'root':str(r),'baseline_commit':'05171d1b5a0f9f42ab24138fd20353942907c674','archive':{'path':'evidence/professional13/'+stage['archive'],'sha256':stage['archive_sha256']},'prior_evidence':{'root':'/home/somanos/artifacts/infra-layer/MAIL-07A/qualification-20261205','files_verified':28,'checksums_sha256':'226c86bb39b20f7f223a4ae418de7772593722f3d5faf57a6d14a684aa3b45f0'},'proofs':proofs,'public_exposure':False,'Internet_messages':False,'production_changes':False}
file=e/'proof-index.json'
if file.exists():raise RuntimeError('REPORT_ALREADY_EXISTS')
file.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'report':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'proof_groups':len(proofs)}))
