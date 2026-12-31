#!/usr/bin/env python3
"""Expurgate owned laboratory receipts; never export messages, keys or raw commands."""
import datetime,hashlib,json,os,pathlib,re,tarfile
os.umask(0o077)
R=pathlib.Path.home()/'artifacts/infra-layer/MAIL-08/candidate-20261230-01'
assert os.uname().nodename=='testbox' and R.is_dir()
with tarfile.open(R/'evidence/cleanup-guest-evidence.tar.gz') as t:
 def read(name):return json.load(t.extractfile('evidence/'+name))
 reports={name:read(name+'.json') for name in ['legacy-admin','administration','security','daily','faults','historical-restore','multidomain-restore','ghost','isolation','rollback','postflight','cleanup']}
 safe={}
 for name,value in reports.items():
  checks=value['checks'];assert checks and all(check['pass'] is True for check in checks),name
  safe[name]={'status':value['status'] if 'status' in value else 'PASS','checks':[{'name':c['name'],'pass':c['pass']} for c in checks]}
 sdk=(R/'evidence/sdk-final-454.log').read_text();assert '# tests 454' in sdk and '# pass 454' in sdk and '# fail 0' in sdk
 producer=[p for p in (R/'evidence').glob('unit-*.log') if re.search(r'341 passed, 0 failed',p.read_text())];assert producer
 profile=[p for p in (R/'evidence').glob('profile-*.log') if '# pass 6' in p.read_text() and '# fail 0' in p.read_text()];assert profile
 policy=(R/'evidence/policy-final-12.log').read_text();assert 'Ran 12 tests' in policy and 'OK' in policy
 fault_files=[];required=['real-interruption-between-native-and-configuration-commit','observer-refuses-incoherent-commit-gap','observer-does-not-repair-config-or-native-state','explicit-reconciliation-recovers-exact-journal','exact-request-replay-reuses-result','changed-intent-under-same-request-id-refused']
 for file in (R/'evidence').glob('faults-failure-*.log'):
  text=file.read_text()
  if all('PASS '+check in text for check in required):fault_files.append(file)
 assert fault_files
 copies={}
 for name in ['historical','multidomain','postrestore']:
  copy=json.loads((R/'evidence'/(name+'-backup.json')).read_text());assert copy['off_server_copy_verified'] and copy['custodian_decryption_verified'] and copy['payload_integrity_verified']
  with tarfile.open(R/'work'/(name+'-decrypted.tar')) as archive:manifest=hashlib.sha256(archive.extractfile('manifest.json').read()).hexdigest()
  restored=name in ['historical','multidomain']
  if restored:assert reports[name+'-restore']['manifest_sha256']==manifest
  copies[name]={'ciphertext_sha256':copy['ciphertext_sha256'],'manifest_sha256':manifest,'off_vm_copy_decrypted_and_payload_verified':True,'actual_restoration_of_this_capture':restored}
 files=[R/'evidence/sdk-final-454.log',max(producer),max(profile),R/'evidence/policy-final-12.log',max(fault_files),R/'evidence/cleanup-guest-evidence.tar.gz']
 result={'contract':'drumee.mail08-qualification/1','verdict':'MAIL_08_MULTIDOMAIN_SMTP_CANDIDATE_QUALIFIED','at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'production_modified':False,'internet_email_count':0,'sdk_source':'f77b1791c97727a3c8dcaa805107df60d3d98b65','sdk_archive_sha256':'220057a2a7df22af217670ac95ae6c5038b0175ee3ba430dc573dce29940f8e1','producer_tested_source':'022e4903f56bf96ce6bd7cc06025f474b0526710','suites':{'sdk':454,'producer_controls':341,'acquisition':6,'transport_policy':12},'reports':safe,'real_native_commit_gap_checks':required,'backup_captures':copies,'neighbors_preserved':reports['cleanup']['neighbors_preserved'],'negative_test_supervision_alerts':reports['cleanup']['supervision_alerts'],'memory_available_kib_after_shutdown':reports['cleanup']['memory_available_kib'],'ghost_version':'6.85.1','lab_mysql_version':'8.0.44-debian','intended_mysql84_image_requires_cpu_v2':True,'full_machine_reboot_tested':False,'public_spf_dmarc_inbox_tests_performed':False,'evidence':{str(file.relative_to(R)):{'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'bytes':file.stat().st_size} for file in files}}
 (R/'evidence/public-qualification.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({'verdict':result['verdict'],'reports':len(safe),'neighbors_preserved':result['neighbors_preserved'],'no_production_change':True}))
