import vs_python38 as v,tempfile,ast,os
from pathlib import Path
from unittest.mock import patch
ast.parse(Path(v.__file__).read_text(),feature_version=(3,8))
for text in ['eval "/usr/bin/env python3 $BASEDIR/main.py $ARGV"','/bin/env python3 main.py "$@"','exec /usr/bin/python3 a','python3 a','PYTHON=/bin/python3','eval "python3 $argv"','/usr/bin/python3.8 a']:
 assert b'/usr/bin/python3.8' in v.transform('t',text.encode()),text
for mode in ['3.8','3.11','invalid','changed','failure','novip','default311']:
 with tempfile.TemporaryDirectory() as tmp:
  base=Path(tmp)
  v.APP=base/'python3.11';v.APP.touch(mode=0o755)
  v.SYS=base/'python3.8';v.SYS.touch()
  v.DEFAULT=base/'python3';v.DEFAULT.symlink_to(v.APP if mode=='3.11' else v.SYS)
  if mode!='3.11':(base/'python3.before-vs').symlink_to(v.APP)
  v.BACK=base/'back'
  v.FILES={n:base/n for n in ('tester','tmdb')}
  v.VIP=base/'vip'
  if mode!='novip':v.VIP.write_bytes((Path(v.__file__).resolve().parents[1] / 'plugin/loader.sh').read_bytes())
  for p in v.FILES.values():
   p.write_text('#!/bin/bash\neval "/usr/bin/env python3 $BASEDIR/main.py $ARGV"\n')
   p.chmod(0o755)
  if mode=='invalid':p.write_text('echo python3')
  orig={f:f.read_bytes() for f in v.FILES.values()}
  if mode=='default311':
   v.execute(mode); assert v.DEFAULT.resolve()==v.APP;continue
  if mode=='failure':
   with patch.object(v,'restore_default',side_effect=OSError('simulated')):
    try:v.execute('apply')
    except OSError:pass
    else:raise AssertionError
   assert all(f.read_bytes()==orig[f] for f in orig);continue
  try:v.execute('check')
  except RuntimeError:
   assert mode=='invalid';assert not v.BACK.exists();continue
  assert not v.BACK.exists()
  vip_before=v.VIP.read_bytes() if v.VIP.exists() else None
  v.execute('apply');v.execute('apply')
  if vip_before: assert v.VIP.read_bytes()==vip_before
  assert v.DEFAULT.resolve()==v.APP and all(b'python3.8' in f.read_bytes() for f in orig)
  if mode=='changed':
   p.write_text('#!/bin/sh\nexit 0')
   try:v.execute('undo')
   except RuntimeError:continue
   raise AssertionError
  v.execute('undo')
  assert all(f.read_bytes()==orig[f] for f in orig) and v.DEFAULT.resolve()==v.APP
print('ALL PASS')
