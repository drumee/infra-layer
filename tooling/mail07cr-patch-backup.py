#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Produce the reviewed failure-reporting patch; never install it or run a backup."""
import argparse,hashlib,pathlib
ORIGINAL='0a89947ae8e51857911f45ac6507f79db37a5d236d59d0cabc2020e3cd7a9073'
PATCHED='0f847cd2ff9de96cf1e387b8f970666bde2cf8e01395a987b4e070f9536e36ec'
def patch(source):
 if hashlib.sha256(source).hexdigest()==PATCHED:return source
 if hashlib.sha256(source).hexdigest()!=ORIGINAL:raise ValueError('BACKUP_PATCH_SOURCE_MISMATCH')
 # This patch contains only the reviewed bounded code extractor and error branch.
 here=pathlib.Path(__file__).resolve().parents[1]/'docs/mail-07c-r/proposals/backup-native-error.diff'
 added=[line[1:] for line in here.read_text().splitlines() if line.startswith('+') and not line.startswith('+++')]
 code='\n'.join(added[:13])+'\n'
 text=source.decode().replace('os.umask(0o077)',code+'os.umask(0o077)',1)
 before=" if p.returncode:raise RuntimeError('backup command failed: '+args[0])"
 after="\n".join(added[13:])
 assert text.count(before)==1
 result=text.replace(before,after,1).encode()
 if hashlib.sha256(result).hexdigest()!=PATCHED:raise ValueError('BACKUP_PATCH_RESULT_MISMATCH')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('output');a=p.parse_args()
 b=patch(pathlib.Path(a.source).read_bytes());out=pathlib.Path(a.output)
 with out.open('xb') as f:f.write(b)
 out.chmod(0o600);print(hashlib.sha256(b).hexdigest())
