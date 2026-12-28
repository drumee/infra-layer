#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Create a fresh controlled professional deployment inside the owned isolated VM."""
import os,pathlib,subprocess
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r==pathlib.Path.home()/'artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01'
assert subprocess.check_output(['hostname'],text=True).strip()=='mail-identity-qualification'
source=pathlib.Path('/opt/mail07cr-src');deb=pathlib.Path.home()/'debian'
# Retain the proven fixture generator, changing only laboratory ownership/paths.
s=(source/'tooling/mail07ar-professional.py').read_text()
s=s.replace("if socket.gethostname()!='testbox' or r!=pathlib.Path.home()/'artifacts/infra-layer/MAIL-07AR/finalization-20261205':raise RuntimeError('TESTBOX_RUN_REQUIRED')", "if socket.gethostname()!='mail-identity-qualification':raise RuntimeError('OWNED_VM_REQUIRED')")
s=s.replace("src=r/'work/src'", "src=pathlib.Path('/opt/mail07cr-src')")
s=s.replace("deb=pathlib.Path(os.environ.get('MAIL07AR_DEBIAN_SOURCE',str(r/'work/debian')))","deb=pathlib.Path.home()/'debian'")
s=s.replace("'-days','2'","'-days','60'")
s=s.replace("archive=pathlib.Path(os.environ.get('MAIL07AR_PROFESSIONAL_ARCHIVE',str(r/'evidence/drumee-infra-layer-0.1.0-alpha.7-mail07ar.1.tgz')))","archive=pathlib.Path.home()/'sdk.tar.gz'")
# Execute only the controlled source fixture, not an installed or downloaded package.
out=r/'work/native-bootstrap.py';out.write_text(s);out.chmod(0o600)
subprocess.run(['python3','-B',str(out)],check=True,env={**os.environ,'MAIL07AR_ATTEMPT':'identity','MAIL07AR_DEBIAN_SOURCE':str(deb),'MAIL07AR_PROFESSIONAL_ARCHIVE':str(pathlib.Path.home()/'sdk.tar.gz')})
