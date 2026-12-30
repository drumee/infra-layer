#!/usr/bin/env python3
"""Pure policy tests. Filesystem ownership and kernel enforcement are separate VM tests."""
import copy,importlib.util,json,pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[2]
def module(name,file):
 s=importlib.util.spec_from_file_location(name,file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
new=module('candidate',ROOT/'deployment/blog01ir/vpn.py');old=module('original',ROOT/'deployment/vpn/vpn.py')
class Policy(unittest.TestCase):
 def setUp(self):
  self.c={'contract':'infra-vpn/1','interface':'wg-infra','role':'initiator','address':'10.200.0.2/32','peer_address':'10.200.0.1/32','public_interface':'ens16','public_address':'159.173.81.93','peer_public_address':'15.235.100.230','listen_port':51821,'peer_port':51820,'endpoint':'15.235.100.230:51820','peer_public_key':'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=','private_key_file':'/etc/infra-vpn/private.key','state_directory':'/var/lib/infra-vpn','ingress_anchor':None,'keepalive':25}
  self.f={'contract':'infra-vpn.smtp-flow/1','owner_uid':23101,'port':1588}
 def validate(self,c):
  original=(new.read,new.safe);new.read=lambda _:json.dumps(c);new.safe=lambda *a,**k:None
  try:return new.config('unit-only')
  finally:new.read,new.safe=original
 def test_original_diagnostics_policy_same_ordered_rules(self):
  a,t=new.nft_rules(self.c);b,u=old.nft_rules(self.c)
  self.assertEqual(t,u);self.assertEqual([x.strip() for x in a.splitlines() if x.strip()],[x.strip() for x in b.splitlines() if x.strip()])
 def test_optional_flow_validates(self):self.c['smtp_flow']=self.f;self.validate(self.c)
 def test_only_exact_host_routes(self):
  for field in ['address','peer_address']:
   c=copy.deepcopy(self.c);c[field]='10.200.0.1/24'
   with self.assertRaises(RuntimeError):self.validate(c)
 def test_wrong_port_rejected(self):
  for port in [25,587,3306,'1588',True]:
   c={**self.c,'smtp_flow':{**self.f,'port':port}}
   with self.assertRaises(RuntimeError):self.validate(c)
 def test_privileged_or_string_uid_rejected(self):
  for uid in [0,99,65535,'23101',True]:
   with self.assertRaises(RuntimeError):self.validate({**self.c,'smtp_flow':{**self.f,'owner_uid':uid}})
 def test_extra_flow_fields_rejected(self):
  with self.assertRaises(RuntimeError):self.validate({**self.c,'smtp_flow':{**self.f,'allow_forwarding':True}})
 def test_server_backend_required(self):
  c={**self.c,'role':'listener','endpoint':None,'keepalive':0,'smtp_flow':self.f}
  with self.assertRaises(RuntimeError):self.validate(c)
 def test_server_exact_backend(self):
  c={**self.c,'role':'listener','endpoint':None,'keepalive':0,'smtp_flow':{**self.f,'backend_address':'10.77.7.254','backend_interface':'br-2ba4acd85227'}};self.validate(c)
  rules=new.nft_rules(c)[0];self.assertIn('ip daddr 10.77.7.254 meta skuid 23101 tcp dport 587',rules)
 def test_public_backend_rejected(self):
  c={**self.c,'role':'listener','endpoint':None,'keepalive':0,'smtp_flow':{**self.f,'backend_address':'1.1.1.1','backend_interface':'ens3'}}
  with self.assertRaises(RuntimeError):self.validate(c)
 def test_tcp_conntrack_priority_and_uid_egress_deny(self):
  rules=new.nft_rules({**self.c,'smtp_flow':self.f})[0]
  self.assertIn('hook output priority -150',rules);self.assertIn('meta skuid 23101 counter drop',rules)
  self.assertNotIn(' masquerade',rules);self.assertNotIn(' dnat ',rules);self.assertNotIn(' snat ',rules)
 def test_encrypted_transport_exact_tuple_precedes_uid_drop(self):
  rules=new.nft_rules({**self.c,'smtp_flow':self.f})[0];udp='ip saddr 159.173.81.93 ip daddr 15.235.100.230 udp sport 51821 udp dport 51820 counter accept'
  self.assertIn(udp,rules);self.assertLess(rules.index(udp),rules.index('meta skuid 23101 counter drop'))
 def test_forwarding_stays_denied(self):
  rules=new.nft_rules({**self.c,'smtp_flow':self.f})[0].split('chain forward')[1]
  self.assertNotIn(' accept\n',rules);self.assertIn('iifname "wg-infra" counter drop',rules);self.assertIn('oifname "wg-infra" counter drop',rules)
if __name__=='__main__':unittest.main()
