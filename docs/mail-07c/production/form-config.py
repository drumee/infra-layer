#!/usr/bin/python3
"""Prepare configuration only. Run as the existing application owner; never overwrite."""
import argparse,json,os,pathlib
p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');a=p.parse_args()
os.umask(0o077)
cfg=json.loads(pathlib.Path(a.source).read_text())
assert cfg['deployment']['owner_uid']==os.getuid(), 'run as deployment owner'
app=cfg['manifest']['application'];form=json.loads(app['environment']['OXY_FORM_CONFIG'])
assert form['smtp'].get('port') in (2525,1587)
form.update(sender='contact@oxymot.fr',recipient='contact@oxymot.fr')
form['smtp'].update(host='172.21.0.1',port=1587,servername='mail.oxymot.fr',user='oxymot-contact')
app['environment']['OXY_FORM_CONFIG']=json.dumps(form,separators=(',',':'),sort_keys=True)
app['healthcheck']['test']=['CMD','node','/app/health.js']
# Preserve original imports, secret references/mounts, image, UID and signing keys.
fd=os.open(a.destination,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,'w') as f:json.dump(cfg,f,indent=2);f.write('\n')
print('Private candidate written; not activated')
