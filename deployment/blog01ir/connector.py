#!/usr/bin/python3
"""Bounded byte-stream relay. No SMTP commands, TLS termination, secrets or DNS."""
import argparse,asyncio,fcntl,ipaddress,json,os,pathlib,socket,stat,struct,time
os.umask(0o007)
def load(name):
 p=pathlib.Path(name)
 for f in [p,*p.parents]:
  s=f.lstat()
  if stat.S_ISLNK(s.st_mode) or s.st_uid!=0 or s.st_mode&0o022:raise ValueError('PROFILE_UNSAFE')
 s=p.stat()
 if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or s.st_size>4096:raise ValueError('PROFILE_UNSAFE')
 c=json.loads(p.read_bytes())
 if set(c)!={'contract','role','uid','link_uid','local_ip','peer_ip','upstream_ip','upstream_port'} or c['contract']!='infra-smtp-connector/1' or c['role'] not in ['client','server'] or c['uid']!=os.getuid() or not 100<=c['uid']<=65534 or not 100<=c['link_uid']<=65534 or c['link_uid']==c['uid']:raise ValueError('PROFILE_INVALID')
 for k in ['local_ip','peer_ip','upstream_ip']:
  a=ipaddress.ip_address(c[k])
  if a.version!=4 or not a.is_private or a.is_loopback or a.is_unspecified or a.is_multicast:raise ValueError('PRIVATE_IPV4_REQUIRED')
 if c['local_ip']==c['peer_ip']:raise ValueError('DISTINCT_PEERS_REQUIRED')
 if c['role']=='client' and (c['upstream_ip']!=c['peer_ip'] or c['upstream_port']!=1588) or c['role']=='server' and (c['upstream_ip'] in [c['local_ip'],c['peer_ip']] or c['upstream_port']!=587):raise ValueError('UPSTREAM_INVALID')
 return c
async def serve(c):
 active=0;recent=[]
 async def handle(reader,writer):
  nonlocal active,recent
  if c['role']=='client':
   uid=struct.unpack('3i',writer.get_extra_info('socket').getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1]
   allowed=uid==c['link_uid']
  else:allowed=writer.get_extra_info('peername')[0]==c['peer_ip']
  now=time.monotonic();recent=[x for x in recent if x>now-60]
  if not allowed or active>=4 or len(recent)>=20:
   writer.close();await writer.wait_closed();return
  recent.append(now);active+=1;up=None
  try:
   source=(c['local_ip'],0) if c['role']=='client' else None
   async with asyncio.timeout(300):
    remote,up=await asyncio.wait_for(asyncio.open_connection(c['upstream_ip'],c['upstream_port'],family=socket.AF_INET,local_addr=source),5)
    budget=12582912
    async def pump(src,dst):
     nonlocal budget
     while True:
      b=await asyncio.wait_for(src.read(65536),60)
      if not b:
       if dst.can_write_eof():dst.write_eof()
       return
      budget-=len(b)
      if budget<0:raise ValueError('BYTE_LIMIT')
      dst.write(b);await asyncio.wait_for(dst.drain(),10)
    async with asyncio.TaskGroup() as group:
     group.create_task(pump(reader,up));group.create_task(pump(remote,writer))
  except (Exception,asyncio.CancelledError):
   # No command, credential, email, payload or exception text is logged.
   print(json.dumps({'event':'CONNECTOR_CLOSED','role':c['role']}),flush=True)
  finally:
   for w in [up,writer]:
    if w:
     w.close()
     try:await w.wait_closed()
     except Exception:pass
   active-=1
 if c['role']=='client':
  root=pathlib.Path('/run/ghost-smtp');s=root.stat()
  if root.is_symlink() or s.st_uid!=c['uid'] or s.st_mode&0o007:raise ValueError('SOCKET_DIRECTORY_UNSAFE')
  lock=os.open(root/'operation.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  p=root/'upstream.sock'
  if p.exists() or p.is_symlink():
   s=p.lstat()
   if not stat.S_ISSOCK(s.st_mode) or s.st_uid!=c['uid']:raise ValueError('SOCKET_FOREIGN')
   p.unlink()
  server=await asyncio.start_unix_server(handle,str(p));p.chmod(0o660)
 else:server=await asyncio.start_server(handle,c['local_ip'],1588,family=socket.AF_INET)
 print(json.dumps({'event':'CONNECTOR_READY','role':c['role']}),flush=True)
 async with server:await server.serve_forever()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--config',required=True);a=p.parse_args()
 asyncio.run(serve(load(a.config)))
