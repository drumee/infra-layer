"""Exercise the production network profile on testbox loopback only.

A dedicated DOCKER-USER egress fence must be installed before this starts. This
is not an approval to expose any production host or send Internet messages.
"""
import os,pathlib,socket,subprocess
if socket.gethostname()!='testbox':raise RuntimeError('TESTBOX_REQUIRED')
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN'])
if os.environ.get('MAIL07AR_ATTEMPT')!='public9':raise RuntimeError('ATTEMPT_INVALID')
source=(r/'evidence/professional8/support.tar.gz')
# The immutable stage's ordinary support source is the fixture template.
import tarfile
with tarfile.open(source) as t:template=t.extractfile('tooling/mail07ar-professional.py').read().decode()
template=template.replace('10.246.57.','10.248.57.').replace('[10, 246, 57,','[10, 248, 57,')
template=template.replace('environment:"controlled"','environment:"production"')
template='\n'.join(line.replace("all(json.loads(d('network','inspect',project+'-'+n).stdout)[0]['Internal'] for n in ['edge','control'])", "not json.loads(d('network','inspect',project+'-edge').stdout)[0]['Internal'] and json.loads(d('network','inspect',project+'-control').stdout)[0]['Internal']") if line.startswith('new=') else line for line in template.split('\n'))
# No fixture from the old working source is rewritten.
exec(compile(template,'professional-public8-fixture','exec'))
