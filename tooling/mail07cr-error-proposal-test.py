#!/usr/bin/env python3
"""Exercise the proposed wrapper failure path without executing its top-level backup."""
import ast,json,pathlib,subprocess,sys,types,unittest
from unittest.mock import patch
p=pathlib.Path(sys.argv.pop(1));tree=ast.parse(p.read_text());selected=[]
for n in tree.body:
 if isinstance(n,ast.Import) or isinstance(n,ast.FunctionDef) and n.name in ['native_error_code','call'] or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['SAFE_NATIVE_ERRORS','CLI'] for t in n.targets):selected.append(n)
space={};exec(compile(ast.Module(body=selected,type_ignores=[]),str(p),'exec'),space)
class ErrorSafety(unittest.TestCase):
 def test_native_host_code_without_private_data(self):
  secret='SYNTHETIC_PRIVATE_SENTINEL';result=types.SimpleNamespace(returncode=7,stdout=json.dumps({'ok':False,'code':'MAIL_PROFESSIONAL_HOST_MISMATCH','details':secret}).encode(),stderr=secret.encode())
  with patch.object(space['subprocess'],'run',return_value=result):
   with self.assertRaises(RuntimeError) as e:space['call'](space['CLI']+['mail','backup-mailbox','private@invalid',secret])
  s=str(e.exception);self.assertIn('MAIL_PROFESSIONAL_HOST_MISMATCH',s);self.assertNotIn(secret,s);self.assertNotIn('private@invalid',s)
 def test_unknown_code_is_not_logged(self):self.assertEqual(space['native_error_code'](b'{"ok":false,"code":"SYNTHETIC_PRIVATE_SENTINEL"}'),'MAIL_BACKUP_CHILD_FAILED')
 def test_malformed_json_is_not_logged(self):self.assertEqual(space['native_error_code'](b'SYNTHETIC_PRIVATE_SENTINEL'),'MAIL_BACKUP_CHILD_FAILED')
 def test_invalid_unicode(self):self.assertEqual(space['native_error_code'](b'\xff'),'MAIL_BACKUP_CHILD_FAILED')
 def test_size_bound(self):self.assertEqual(space['native_error_code'](b'x'*65537),'MAIL_BACKUP_CHILD_FAILED')
 def test_unexpected_shape(self):self.assertEqual(space['native_error_code'](b'[]'),'MAIL_BACKUP_CHILD_FAILED')
 def test_success_is_not_an_error(self):self.assertEqual(space['native_error_code'](b'{"ok":true,"code":"MAIL_PROFESSIONAL_HOST_MISMATCH"}'),'MAIL_BACKUP_CHILD_FAILED')
 def test_wrong_code_type(self):self.assertEqual(space['native_error_code'](b'{"ok":false,"code":[]}'),'MAIL_BACKUP_CHILD_FAILED')
 def test_success_bytes_unchanged(self):
  with patch.object(space['subprocess'],'run',return_value=types.SimpleNamespace(returncode=0,stdout=b'UNCHANGED',stderr=b'')):self.assertEqual(space['call'](space['CLI']),b'UNCHANGED')
 def test_non_native_output_does_not_inject_code(self):
  with patch.object(space['subprocess'],'run',return_value=types.SimpleNamespace(returncode=1,stdout=b'{"ok":false,"code":"MAIL_PROFESSIONAL_HOST_MISMATCH"}',stderr=b'')):
   with self.assertRaises(RuntimeError) as e:space['call'](['/usr/bin/gpg'])
  self.assertIn('MAIL_BACKUP_CHILD_FAILED',str(e.exception));self.assertNotIn('MAIL_PROFESSIONAL_HOST_MISMATCH',str(e.exception))
unittest.main(verbosity=2)
