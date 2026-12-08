#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
[[ $(id -u) != 0 && $(uname -m) == x86_64 ]]
root=$(pwd)
work="$root/.flatpak-work"
[[ ! -e "$work" ]] || { echo "Archive .flatpak-work before resolving again."; exit 1; }
mkdir -p "$work/source"
git archive HEAD preview data LICENSE | tar -x -C "$work/source"
git rev-parse HEAD > "$work/source-commit"
cp packaging/flatpak/{manifest.json,patch.py,view-app,lock.py} "$work/"
cp requirements{,-ocr,-translate}.txt "$work/"
flatpak remote-add --user --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
flatpak install --user -y flathub org.gnome.Platform//50 org.gnome.Sdk//50
# Network only in a dedicated temporary SDK sandbox, not in the final app.
flatpak run --user --sandbox --share=network --filesystem="$work" --command=python3 org.gnome.Sdk//50 -I "$work/lock.py" prepare "$work"
python3 -I "$work/lock.py" verify "$work"
cd "$work"
flatpak info --user --show-commit org.gnome.Sdk//50 > sdk-commit
flatpak info --user --show-commit org.gnome.Platform//50 > runtime-commit
flatpak-builder --user --arch=x86_64 --download-only --force-clean build manifest.json
sha256sum dependencies.json
echo "Review dependency lock before approving build."
