"""Run the launcher from an installer-generated ZIP against isolated interpreter paths."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

with tempfile.TemporaryDirectory(prefix="loader test ") as tmp:
    root = Path(tmp)
    package = root / "VideoInfoPlus.zip"
    subprocess.run(["node", "test-setup.cjs", str(package)], check=True)
    with ZipFile(package) as z:
        z.extractall(root)
    plugin = root / "VideoInfoPlus"
    script = (plugin / "loader.sh").read_text()
    assert script == Path("plugin/loader.sh").read_text()
    assert "for py in /usr/bin/python3.8 /bin/python3.8 python3 " in script
    stub = root / "bin"
    stub.mkdir()
    # Replace only the candidate paths to avoid depending on the CI host layout.
    script = script.replace("/usr/bin/python3.8", '"$TESTBIN/primary"').replace(
        "/bin/python3.8", '"$TESTBIN/secondary"')
    script = script.replace("python3 /var/packages/Python3/target/usr/local/bin/python3 /usr/local/bin/python3 /usr/bin/python3;", "python3;")
    script = script.replace('export PATH=', '# export PATH=')
    loader = plugin / "loader.sh"
    loader.write_text(script)
    log = root / "calls"
    env = dict(os.environ, TESTBIN=str(stub), PATH=str(stub), LOG=str(log), REAL=sys.executable)
    title = "A title ' with spaces & 한글"
    for name in ("primary", "secondary", "python3"):
        exe = stub / name
        exe.write_text("""#!/bin/sh
echo "${0##*/}" >> "$LOG"
[ "$FAIL" != all ] && [ "$FAIL" != "${0##*/}" ] || exit 1
exec "$REAL" "$@"
""")
        exe.chmod(0o755)
    for fail, expected in [("", ["primary","primary"]),
                           ("primary", ["primary","secondary","secondary"]),
                           ("all", ["primary","secondary","python3"]),
                           ("missing", ["python3","python3"])]:
        if fail == "missing":
            for name in ("primary","secondary"):
                (stub/name).unlink()
        log.write_text("")
        env["FAIL"] = fail
        example = json.loads((plugin/"INFO").read_text())["test_example"]["movie"]
        args = ["--type","movie","--input",json.dumps(example),"--lang","krn","--extra",title]
        run = subprocess.run(["/bin/bash","-p",str(loader),*args], cwd="/", env=env,
                             capture_output=True, text=True, timeout=10)
        assert log.read_text().splitlines() == expected, run
        if fail == "all":
            assert run.returncode and "requires Python" in run.stderr
        else:
            assert run.returncode == 0 and json.loads(run.stdout)["result"][0]["title"] == example["title"], run
        print("loader", fail or "preferred", "OK", sys.version)
