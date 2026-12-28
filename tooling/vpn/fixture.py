#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Synthetic networking in the dedicated VPN VM, never production."""
import pathlib,subprocess,sys
assert pathlib.Path('/var/lib/cloud/data/instance-id').read_text().strip()=='infra-vpn-01-isolated-20261228'
def run(a):subprocess.run(a,check=True,stdout=subprocess.DEVNULL)
if sys.argv[1]=='up':
 run(['ip','link','add','vpn01-pub','type','bridge']);run(['ip','addr','add','198.18.0.1/24','dev','vpn01-pub']);run(['ip','-6','addr','add','fd00:200::1/64','dev','vpn01-pub']);run(['ip','link','set','vpn01-pub','up'])
 for name,num in [('b',2),('x',3)]:
  ns='vpn01-'+name;run(['ip','netns','add',ns]);run(['ip','link','add','vpn01-'+name+'-host','type','veth','peer','name','public0','netns',ns]);run(['ip','link','set','vpn01-'+name+'-host','master','vpn01-pub']);run(['ip','link','set','vpn01-'+name+'-host','up'])
  for args in [['link','set','lo','up'],['addr','add','198.18.0.'+str(num)+'/24','dev','public0'],['-6','addr','add','fd00:200::'+str(num)+'/64','dev','public0'],['link','set','public0','up'],['route','add','default','via','198.18.0.1']]:run(['ip','-n',ns,*args])
 rules='''table inet vpn01_legacy {
 chain input { type filter hook input priority 0; policy drop;
 iifname "lo" accept
 ct state established,related accept
 tcp dport {22,18080,18081} accept
 ip protocol icmp accept
 meta l4proto ipv6-icmp accept
 udp sport 67 udp dport 68 accept
 }
}'''
 subprocess.run(['nft','-f','-'],input=rules.encode(),check=True)
elif sys.argv[1]=='down':
 for ns in ['vpn01-b','vpn01-x']:run(['ip','netns','delete',ns])
 run(['ip','link','delete','vpn01-pub']);run(['nft','delete','table','inet','vpn01_legacy'])
else:raise RuntimeError('INVALID_FIXTURE_ACTION')
