#!/usr/bin/env nix-shell
#! nix-shell -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i bash -p bash -p cacert -p jq -p parallel
set -euo pipefail

grep -h -o -E 'ghcr.io/frenchroomba/.*@sha256:[a-f0-9]{64}' */k8s/*.yaml | sed 's/@.*/:latest/' | parallel --bar -I IMG "docker pull --platform linux/amd64 IMG"

grep -h -o -E 'ghcr.io/frenchroomba/.*@sha256:[a-f0-9]{64}' */k8s/*.yaml | while read url
do
    sed -i.bak "s!$url!$(docker image inspect "${url%@*}" --format='{{index .RepoDigests 0}}')!" */k8s/*.yaml
    rm */k8s/*.yaml.bak
done

