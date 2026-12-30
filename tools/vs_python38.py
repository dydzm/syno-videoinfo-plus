#!/usr/bin/python3.8
"""DSM 7.1 Video Station scoped Python selection. Run with python3.8 -I -B.
check: read-only; apply: back up and patch; undo: restore only package loaders.
default311: restore only the verified previous default, even if loaders are unknown.
No AppArmor changes, no package restarts, no runtime downloads.
"""
import os, sys, stat, re, hashlib, subprocess, tempfile, json, fcntl
from pathlib import Path

P = Path('/var/packages/VideoStation')
DEFAULT = Path('/usr/bin/python3')
SYS = Path('/usr/bin/python3.8')
APP = Path('/volume1/@appstore/python311/bin/python3.11')
BACK = Path('/root/vs-python38-backups')
FILES = {n:P/'target/plugins'/n/'loader.sh' for n in ('syno_plugin_tester','syno_themoviedb')}
VIP = P/'var/plugins/VideoInfoPlus/loader.sh'
VIP_HASH = '5415be401e11c706a6a584c52957789f3595ac103e66d2e8bd3b9c74239114b8'
VIP_PREFERRED = '40e6102aea564ce0447ac606b8a5d7a7319489cb20d8eb6d60789b3ee2680763'
PIN = '/usr/bin/python3.8'
TOKEN = re.compile(r'(?<![\w./$-])(?:(?:/usr)?/bin/)?python3(?:\.8)?(?![\w./-])')
PREFIX = re.compile(r"""(?:^|[;&|(\x60])\s*(?:then\s+|if\s+)?(?:eval\s+["']?\s*)?(?:exec\s+)?(?:(?:(?:/usr)?/bin/)?env\s+)?["']?$|^\s*(?:export\s+)?(?:PYTHON(?:3)?(?:_?(?:BIN|CMD|PATH_BIN|EXE))?|PY3)\s*=\s*["']?$""",re.I)

def need(ok, msg):
    if not ok:
        raise RuntimeError(msg)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check_default():
    need(os.path.samefile('/bin','/usr/bin'), 'Different bin directories; no auto-repair')
    need(APP.is_file() and os.access(APP,os.X_OK), '3.11 package missing')
    need(DEFAULT.is_symlink(), 'Default is not a symbolic link')
    dest = DEFAULT.resolve(strict=True)
    if dest == APP.resolve(strict=True):
        print('Default: 3.11 (unchanged)')
        return
    prev = DEFAULT.with_name('python3.before-vs')
    need(dest == SYS and prev.is_symlink() and os.readlink(prev)==str(APP),
         'Unrecognized default or missing verified python3.before-vs')
    print('Default: 3.8 -> 3.11 using verified previous target')

def restore_default():
    check_default()
    if DEFAULT.resolve() == APP.resolve():
        return
    # Change the link atomically. Leave both previous backups intact.
    with tempfile.TemporaryDirectory(prefix='.vs-link-',dir=str(DEFAULT.parent)) as d:
        link = Path(d)/'python3'
        link.symlink_to(APP)
        os.replace(link,DEFAULT)

def read_loader(p):
    st = p.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size<131072
         and not st.st_mode & 0o6002, 'Unsafe file type/mode: '+str(p))
    return p.read_bytes()

def syntax(data):
    proc = subprocess.run(['/bin/bash','--noprofile','--norc','-n'],input=data,
        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env={'PATH':'/bin:/usr/bin'})
    need(proc.returncode==0,'Loader syntax check failed')

def transform(name, data):
    syntax(data)
    if name=='VideoInfoPlus':
        if digest(data)==VIP_PREFERRED:
            return data
        if digest(data)==VIP_HASH:
            return re.sub(br'^for py in python3 .*; do$',b'for py in /usr/bin/python3.8; do',data,flags=re.M)
        need(b'for py in /usr/bin/python3.8; do' in data,'Unknown VideoInfoPlus version')
        return data
    lines = data.decode('utf-8').splitlines(True)
    found = 0
    for i,line in enumerate(lines):
        if line.lstrip().startswith('#'):
            continue
        for m in reversed(list(TOKEN.finditer(line))):
            if not PREFIX.search(line[:m.start()]):
                need(False, '%s: unexpected python3 reference on line %d' % (name,i+1))
            line = line[:m.start()]+PIN+line[m.end():]
            found += 1
        lines[i] = line
    need(found, name+': no supported Python launcher found')
    return ''.join(lines).encode('utf-8')

def replace(p, src, dst):
    need(read_loader(p)==src,'File changed since check: '+str(p))
    st = p.stat()
    fd, tmp = tempfile.mkstemp(dir=str(p.parent),prefix='.vs-py-')
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(dst)
            f.flush()
            os.fchown(f.fileno(),st.st_uid,st.st_gid)
            os.fchmod(f.fileno(),stat.S_IMODE(st.st_mode))
            for key in os.listxattr(p):
                os.setxattr(f.fileno(),key,os.getxattr(p,key))
            os.fsync(f.fileno())
        need(read_loader(p)==src,'Concurrent package change')
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def execute(action):
    check_default()
    if action=='default311':
        restore_default()
        return
    files = dict(FILES)
    if VIP.is_file():
        files['VideoInfoPlus']=VIP
    plan = {}
    if action=='undo':
        root = BACK/'active'
        records = json.loads((root/'manifest.json').read_text())
        for name, pair in records.items():
            p = files[name]
            current = read_loader(p)
            old = (root/name).read_bytes()
            need(digest(old)==pair[0] and digest(current) in pair,
                 'Backup mismatch or package updated; refusing to overwrite '+name)
            if current!=old:
                syntax(old)
                plan[name]=(current,old)
    else:
        for name,p in files.items():
            old = read_loader(p)
            new = transform(name,old)
            if name == 'VideoInfoPlus' and digest(old) == VIP_PREFERRED:
                print(name, 'already prefers Python 3.8 (unchanged)')
                continue
            syntax(new)
            print(name, '-> '+PIN if old!=new else 'already pinned')
            if old!=new:
                plan[name]=(old,new)
        if action=='check':
            print('CHECK OK (no files changed)')
            return
        if plan:
            BACK.mkdir(mode=0o700,exist_ok=True)
            need(not BACK.is_symlink() and BACK.stat().st_uid==os.geteuid()
                 and not BACK.stat().st_mode & 0o077,'Unsafe backup directory')
            root=BACK/'active'
            need(not root.exists(),'Existing backup; undo or inspect it first')
            staging=Path(tempfile.mkdtemp(dir=str(BACK),prefix='snapshot-'))
            records={}
            for name,(old,new) in plan.items():
                (staging/name).write_bytes(old)
                records[name]=[digest(old),digest(new)]
            (staging/'manifest.json').write_text(json.dumps(records))
            staging.rename(root)
            print('Backup:',root)
    done=[]
    try:
        for name,(old,new) in plan.items():
            replace(files[name],old,new)
            done.append(name)
            need(read_loader(files[name])==new,'Write verification failed')
        if action=='apply':
            restore_default()
    except BaseException:
        for name in reversed(done):
            old,new=plan[name]
            replace(files[name],new,old)
        raise
    if action=='undo':
        archive=Path(tempfile.mkdtemp(dir=str(BACK),prefix='restored-'))
        root.rename(archive/'snapshot')
        print('UNDO OK: restored loaders only. Default unchanged.')
    else:
        print('APPLY OK: default 3.11; Video Station loaders 3.8. Verify in the web UI.')

def main():
    os.umask(0o077)
    need(os.geteuid()==0,'Use sudo with /usr/bin/python3.8 -I -B')
    need(sys.version_info[:2]==(3,8) and Path(sys.executable).resolve()==SYS,
         'Use /usr/bin/python3.8 -I -B')
    need(sys.flags.isolated and sys.dont_write_bytecode,'Use -I -B')
    action=sys.argv[1] if len(sys.argv)==2 else 'check'
    need(action in ('check','apply','undo','default311'),'check | apply | undo | default311')
    import ssl, urllib.request, argparse
    lock=os.open('/root',os.O_RDONLY|os.O_DIRECTORY)
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    execute(action)

if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        print('STOP:',str(exc),file=sys.stderr)
        sys.exit(1)
