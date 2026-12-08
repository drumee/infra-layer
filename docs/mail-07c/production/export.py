#!/usr/bin/python3
"""Restricted SSH command: stream only the latest sealed production backup."""
import json,os,pathlib,re,stat,sys
root=pathlib.Path('/srv/infra-mail-pilot-backups/production-exports')
v=json.loads((root/'latest.json').read_text())
if not re.fullmatch(r'[0-9]{8}T[0-9]{6}Z-[a-f0-9]{32}\.gpg',v['file']):raise SystemExit(2)
fd=os.open(root/v['file'],os.O_RDONLY|os.O_NOFOLLOW);s=os.fstat(fd)
if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or s.st_size!=v['bytes']:raise SystemExit(3)
sys.stdout.buffer.write(json.dumps(v).encode()+b'\n');sys.stdout.buffer.flush()
with os.fdopen(fd,'rb') as f:
 for b in iter(lambda:f.read(1048576),b''):sys.stdout.buffer.write(b)
