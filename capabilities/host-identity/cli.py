#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""One-shot host-identity capsule. Root authority; no unreviewed host exceptions."""
import argparse,json,os,pathlib,stat,sys
sys.dont_write_bytecode=True
folder=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
import engine as E

def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['plan','apply','reconcile','rollback','status']);p.add_argument('--profile');p.add_argument('--target');p.add_argument('--request-id');p.add_argument('--plan');p.add_argument('--out');p.add_argument('--approval-file');p.add_argument('--approval-sha256');a=p.parse_args()
 if os.getuid()!=0:E.refuse('HOST_IDENTITY_ROOT_REQUIRED')
 E.safe_path(folder)
 for f in folder.iterdir():
  if f.is_file() and f.suffix in ('.py','.js'):
   st=E.safe_path(f)
   if st.st_uid!=0 or st.st_mode&0o022 or st.st_nlink!=1:E.refuse('HOST_IDENTITY_CAPSULE_UNSAFE')
 if a.action=='plan':
  v=E.plan(E.profile_read(a.profile),a.target,a.request_id);E.atomic(a.out,E.canonical(v)+b'\n');return {'ok':True,'plan_sha256':E.digest(E.canonical(v)),'capsule_sha256':E.capsule_hash(),'operation_id':v['operation_id']}
 v=E.decode(E.file_bytes(a.plan));m=E.Migration(v)
 if a.action=='status':return m.result(m._journal())
 if not a.approval_file or not a.approval_sha256:E.refuse('HOST_IDENTITY_AUTHORITY_REQUIRED')
 fd=E.open_authority(a.approval_file)
 try:return getattr(m,a.action)(fd,a.approval_sha256)
 finally:os.close(fd)
if __name__=='__main__':
 try:print(json.dumps(main()))
 except E.Refusal as e:print(json.dumps({'ok':False,'code':e.code}));sys.exit(1)
 except Exception as e:print(json.dumps({'ok':False,'code':'HOST_IDENTITY_INTERNAL_FAILURE','type':type(e).__name__}));sys.exit(1)
