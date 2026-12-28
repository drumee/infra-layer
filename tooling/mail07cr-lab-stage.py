# SPDX-License-Identifier: AGPL-3.0-only
import os,pathlib,subprocess,sys
r=pathlib.Path(os.environ['DRUMEE_ARTIFACT_RUN']);assert r.name=='candidate-20261228-01'
def run(a,**kw):return subprocess.run(a,check=True,**kw)
outer=['docker','exec','-u','0','mail07cr-identity-vm'];ssh=outer+['ssh','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-p','2222','lab@127.0.0.1']
# Copy transport into owned bind mount, then into owned guest.
run(['cp',str(r/'source.tar.gz'),str(r/'work/vm/source.tar.gz')])
run(outer+['scp','-i','/vm/id_ed25519','-o','UserKnownHostsFile=/vm/known_hosts','-P','2222','/vm/source.tar.gz','lab@127.0.0.1:/home/lab/source.tar.gz'])
run(ssh+['sudo mkdir -p /opt/mail07cr-src; sudo tar -xzf /home/lab/source.tar.gz -C /opt/mail07cr-src; sudo chown -R root:root /opt/mail07cr-src; sudo chmod -R go-w /opt/mail07cr-src; sudo test -f /root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01/artifact-manifest.json || sudo python3 -B /opt/mail07cr-src/tooling/artifacts.py init infra-layer MAIL-07C-R candidate-20261228-01'])
# Root test process has a separate execution tree; record its stdout on testbox through canonical lease.
if '--stage-only' not in sys.argv:run(ssh+['sudo env DRUMEE_ARTIFACT_RUN=/root/artifacts/infra-layer/MAIL-07C-R/candidate-20261228-01 python3 -I -B /opt/mail07cr-src/tooling/mail07cr-identity-test.py /opt/mail07cr-src/capabilities/host-identity'])
