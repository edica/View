# View Flatpak (experimental full-feature profile)

Based on the existing View source, without removing viewer features. GNOME 50, x86_64; Wayland-first. The application does not request network, host/home filesystem, raw input or host command execution by default. File access uses GTK portals. This is not a completed security audit.

## Build
Install flatpak and flatpak-builder through your distribution. Run from the repository:
```sh
bash packaging/flatpak/prepare.sh
# Review .flatpak-work/dependencies.json and requirements.lock before proceeding.
bash packaging/flatpak/build.sh APPROVED_SHA256
```
The second command expects the SHA-256 printed by the first command. Install locally with `flatpak install --user ./dist/View-security.flatpak`. No automatic installation or release. Keep the original license and copyright notice. Commercial use/distribution requires upstream permission.

## Feature coverage (planned, not verified)
- PDF editing/annotation/forms/signing with mouse, image editing, CAD/3D, Markdown, text, tables: upstream code kept.
- PDF compression: Ghostscript source pinned to official SHA-256.
- Video/audio: GTK sink and playbin3 required at build time. Codec availability and hardware decoding still need validation.
- OCR: RapidOCR and ONNX Runtime bundled; offline model availability and searchable PDF tests required.
- Translation: CTranslate2 and SentencePiece bundled. Language packs and high-quality llama.cpp model must be provisioned separately. The upstream high-quality server uses loopback HTTP and may need runtime network namespace changes; verify offline operation before releasing. Upstream model downloads require explicit temporary network access. Do not open sensitive documents in a network-enabled test session. Do not grant permanent network access just to fetch models.
- Touchpad signing: raw evdev not granted; mouse/pen remains available. A narrowly scoped, separately reviewed host helper or input portal integration is needed.
- Quick Look, screenshot watcher and file-manager actions: upstream disables some in Flatpak; COSMIC-specific host integration is a separate task. No host helper installed automatically.
- Tray: StatusNotifier support may need a scoped D-Bus permission; test in COSMIC. Tabs/split view retained.
- Updates: disabled in-app; use reviewed Flatpak builds.
- Portal editing, atomic replacement and multi-file operations need integration tests; access may be limited to selected files.

## Safety
Wheels are downloaded in an SDK sandbox and checked against PyPI's SHA-256; this validates integrity, not author trust. Initial dependency resolution is floating until reviewed; no complete lock has been audited. Native source archives are hash-pinned. The GNOME SDK/runtime commits are checked between preparation and build. No package code runs in the download step intentionally, but dependency/build tools are not fully audited. Do not use untrusted bundles or install in your main environment until CI and isolated tests pass.
