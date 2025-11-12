#!/usr/bin/env nix-shell
#! nix-shell -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i python3 -p python3 -p python3Packages.requests -p python3Packages.pyjwt
import sys
import tomllib
import subprocess
import os
import tempfile
import shutil
import re
import time
import requests
import jwt
import secrets


os.chdir(os.path.dirname(os.path.abspath(__file__)))

chal_name = sys.argv[1]
toml = tomllib.load(open(f"{chal_name}/challenge.toml", "rb"))

def main_check(remote_arg):
    for attempt in range(3):
        try:
            print(f"ATTEMPT {attempt+1}", file=sys.stderr)
            process = subprocess.Popen([f"./"+toml["checks"]["script"], remote_arg], cwd=chal_name, stdout=subprocess.PIPE)
            all_stdout = b""
            for c in iter(lambda: process.stdout.read(1), b""):
                all_stdout += c
                sys.stderr.buffer.write(c)

            assert toml["flag"].encode() in all_stdout, "FAIL: stdout did not include prod flag"
            print("\033[0;32mPASS: stdout includes prod flag\033[0m")
            break
        except Exception as e:
            if attempt == 2:
                raise e
            else:
                print("checker failed, retrying...", file=sys.stderr)
            time.sleep(2**(attempt))


if "script" in toml["checks"]:
    if "connection_type" in toml and toml["connection_type"] == "INSTANCED":
        teamname = "check_prod_"+secrets.token_hex(16)
        print("Creating an instance...", file=sys.stderr)

        tok = jwt.encode({"sub": teamname, "owner_id": teamname, "iat": 0, "eat": 9999999999, "aud": "instancer.ctf.frenchroomba.nz"}, "xFFL7sTddcgKrpzr84QVMnkZCpQXWIuOnGOGsDzF627wpbBJZf", algorithm="HS256")

        res = requests.post(f"https://instancer.ctf.frenchroomba.nz/api/deployments/{chal_name}", json={"reset": False, "extend": False}, headers={"Authorization": f"Bearer {tok}"})
        res.raise_for_status()

        host = res.json()["deployment"]["host"]
        print(f"Instance is at {host}", file=sys.stderr)
        print(f"Waiting for GET / to not 500...", file=sys.stderr)
        while requests.get(f"https://{host}").status_code >= 500:
            print(".", end="", flush=True, file=sys.stderr)

        print(file=sys.stderr)

        try:
            main_check(f"https://{host}")
        finally:
            print("Deleting instance...", file=sys.stderr)
            res = requests.delete(f"https://instancer.ctf.frenchroomba.nz/api/deployments/{chal_name}", headers={"Authorization": f"Bearer {tok}"})
            res.raise_for_status()

    else:
        main_check(toml["checks"]["remote-arg"])
else:
    print("WARN: only build checks implemented", file=sys.stderr)
