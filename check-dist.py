#!/usr/bin/env python3
import sys
import tomllib
import subprocess
import os
import tempfile
import shutil
import re
import time

os.chdir(os.path.dirname(os.path.abspath(__file__)))

chal_name = sys.argv[1]
toml = tomllib.load(open(f"{chal_name}/challenge.toml", "rb"))

with tempfile.TemporaryDirectory() as tmpdir:
    print("checking in " + tmpdir)
    for f in toml["publish_files"]:
        if os.path.isdir(f"{chal_name}/{f}"):
            shutil.copytree(f"{chal_name}/{f}", tmpdir+"/"+f.strip("/").rsplit('/',1)[-1])
        else:
            shutil.copy(f"{chal_name}/{f}", tmpdir)
    print("copied")

    if subprocess.run(["rg", "-uuu", "-P", "kawaiicon{TEST}"], cwd=tmpdir).returncode != 0:
        print("WARN: the dist directory does not contain the test flag kawaiicon{TEST}!")
    else:
        print("PASS: dist dir includes test flag")

    if subprocess.run(["rg", "-uuu", "-P", "kawaiicon{(?!TEST).*}"], cwd=tmpdir).returncode == 0:
        print("FAIL: the dist directory contained a non-test flag!")
        exit(1)
    else:
        print("PASS: dist dir lacks prod flag")


    if "checks" in toml:
        try:
            subprocess.run("docker compose up --build -d", shell=True, cwd=tmpdir, check=True)

            if "script" in toml["checks"]:
                for attempt in range(3):
                    try:
                        print(f"ATTEMPT {attempt}")
                        process = subprocess.Popen([f"./"+toml["checks"]["script"], toml["checks"]["local-arg"]], cwd=chal_name, stdout=subprocess.PIPE)
                        all_stdout = b""
                        for c in iter(lambda: process.stdout.read(1), b""):
                            all_stdout += c
                            sys.stdout.buffer.write(c)

                        assert b'kawaiicon{TEST}' in all_stdout, "FAIL: stdout did not include test flag"
                        print("PASS: stdout includes test flag")

                        assert not re.match(b"kawaiicon{(?!TEST).*}", all_stdout), "FAIL: stdout included non-test flag"
                        print("PASS: stdout lacks includes prod flag")
                        break
                    except Exception as e:
                        if attempt == 2:
                            raise e
                        else:
                            print("checker failed, retrying...")
                        time.sleep(2**(attempt))
                else:
                    print("WARN: only build checks implemented")
        finally:
            subprocess.run("docker compose down -t 0", shell=True, cwd=tmpdir)

    else:
        print("WARN: no checks implemented")

        
