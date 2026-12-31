#!/usr/bin/env python3
"""Functional rollback through the authority, preserving mail, audit and reservations."""
import importlib.util,pathlib,sys,sqlite3
s=importlib.util.spec_from_file_location('common',pathlib.Path(__file__).with_name('lab-common.py'));m=importlib.util.module_from_spec(s);sys.modules['common']=m;s.loader.exec_module(m)
from common import *
report={'checks':[]};root=B/'service';db=root/'durable/operator-state/admin/registry.sqlite3';inode=db.stat().st_ino
def check(n,v):
 report['checks'].append({'name':n,'pass':bool(v)});save('rollback.json',report);print(('PASS ' if v else 'FAIL ')+n,flush=True)
 if not v:raise RuntimeError(n)
names=['mail08-authority-'+role+'-1' for role in ['postfix','dovecot','opendkim','policy']]
def lifecycles():return {c['Name']:(c['Id'],c['State']['StartedAt']) for c in json.loads(run(['docker','inspect',*names]).stdout)}
before=lifecycles();run(['docker','stop','mail08-smtp-link','mail08-ghost-ghost-1','mail08-ghost-db-1'])
check('application-shutdown-does-not-change-provider-lifecycles',before==lifecycles())
for account in ['ghost-somanos','quota-app','quota-day']:cli('account','delete',account,mutate=True)
for domain in ['application.test','somanos.com']:cli('sender-domain','delete',domain,mutate=True)
value=cli('schema','down',mutate=True);check('functional-schema-rollback-preserves-database-inode',value['data']['schema_version']==0 and db.stat().st_ino==inode)
current=json.loads((root/'durable/registry/public/current.json').read_text());baseline=json.loads((B/'prepared.json').read_text())['plan']['registry']
for mailbox in baseline['mailboxes']:mailbox.setdefault('credential_generation',1)
check('all-receiving-mailbox-identities-and-aliases-preserved',current['mailboxes']==baseline['mailboxes'] and current['aliases']==baseline['aliases'])
check('only-original-receiving-domains-remain',json.loads(C.read_text())['service']['domains']==['oxymot.fr','pilot.oxymot.fr'] and not json.loads(C.read_text())['service'].get('sender_domains'))
check('old-smtp-account-remains-functional-without-ghost',probe(dict(action='send',user='ghost',sender='contact@oxymot.fr',tag='after-functional-rollback'))['ok'])
check('historic-and-new-ghost-mail-not-deleted',bool(probe(dict(action='imap',user='second@oxymot.fr',tag='mail08-inbound')).get('messages')) and bool(probe(dict(action='imap',user='second@oxymot.fr',tag='somanos.mail08.invalid')).get('messages')))
cli('schema','up',mutate=True);connection=sqlite3.connect(db);retired=[json.loads(row[0]) for row in connection.execute('SELECT data FROM sender_domains')];migrations=connection.execute('SELECT count(*) FROM schema_migrations').fetchone()[0];connection.close()
check('schema-reapply-preserves-retirement-reservations-and-audit',len(retired)==2 and all(domain['deleted'] for domain in retired) and migrations>=3 and db.stat().st_ino==inode)
cli('sender-domain','create','somanos.com',opts=['--dkim-selector','mail08','--key-ref','secret:mail-dkim/somanos','--key-file',str(B/'keys/somanos.pem')],mutate=True,expected='MAIL_ADDRESS_CONFLICT');check('retired-identities-cannot-be-reused-by-reapply',True)
report['status']='PASS_FUNCTIONAL_ROLLBACK_AND_PRESERVATION';save('rollback.json',report)
