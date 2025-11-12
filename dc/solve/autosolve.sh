#!/usr/bin/env nix-shell
#! nix-shell --pure -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i bash -p bash -p curl -p cacert
set -euo pipefail
curl -v $1 -H 'Token: admin:ec9d43d1d9fa896df239aa7b40b883dae7ee08915ea1598b33dbfbbe772ce7080000000000000000000000000000000000000000000000000000000000000000'
