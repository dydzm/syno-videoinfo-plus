"""Exercise the diagnostic with a local stub. No sudo, NAS or network."""
import os
from pathlib import Path
import subprocess
import tempfile

script = Path("tools/diagnose.sh").read_text()
assert Path("probe/INFO").read_text() in script
assert Path("probe/loader.sh").read_text().split("\n",1)[1] in script
body = script.split("<<'VIDEOINFO_DIAGNOSTIC'\n")[1].split("\nVIDEOINFO_DIAGNOSTIC")[0]
body = body.replace(' = nobody ]', ' = "$(id -un)" ]')
with tempfile.TemporaryDirectory() as tmp:
    tester = Path(tmp)/"tester"
    body = body.replace('/var/packages/VideoStation/target/plugins/syno_plugin_tester/loader.sh',str(tester))
    for scenario in ['absent','normal','different','failed']:
        if scenario != 'absent':
            tester.write_text("""#!/bin/sh
while [ "$1" != --path ]; do shift; done
if [ "$MODE" = failed ]; then echo 'execute plugin fail'; exit 5; fi
if [ "$MODE" = normal ]; then title=Parasite; else title=Other; fi
/bin/bash "$2" --input "$title"
""")
            tester.chmod(0o700)
        run = subprocess.run(['/bin/sh'],input=body,text=True,capture_output=True,env=dict(os.environ,MODE=scenario))
        output = run.stdout
        assert run.returncode == (2 if scenario == 'absent' else 0),run
        if scenario == 'absent':
            assert 'missing or unreadable' in output
        else:
            assert output.count(': OK') == 2,run
            assert output.count('called=yes') == (0 if scenario == 'failed' else 4),run
            assert output.count('"title":"Parasite"') == dict(normal=4,different=2,failed=0)[scenario],run
        print(scenario,'OK')
