#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../../.flatpak-work"
[[ $(id -u) != 0 && $(uname -m) == x86_64 ]]
[[ $# == 1 && $1 =~ ^[a-f0-9]{64}$ ]]
[[ $(sha256sum dependencies.json | cut -d' ' -f1) == "$1" ]]
[[ $(git -C .. rev-parse HEAD) == $(cat source-commit) ]]
[[ $(flatpak info --user --show-commit org.gnome.Sdk//50) == $(cat sdk-commit) ]]
[[ $(flatpak info --user --show-commit org.gnome.Platform//50) == $(cat runtime-commit) ]]
python3 -I lock.py verify .
flatpak-builder --user --arch=x86_64 --disable-download --disable-cache --force-clean --repo=repo build manifest.json
mkdir -p ../dist
flatpak build-bundle --arch=x86_64 repo ../dist/View-security.flatpak io.github.zdong104.View security
(cd ../dist && sha256sum View-security.flatpak > View-security.flatpak.sha256)
