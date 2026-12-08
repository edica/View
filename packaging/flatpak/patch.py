"""Only packaging-specific changes; no upstream feature code removed."""
from pathlib import Path
def replace(path, old, new):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"Unexpected upstream source: {path}: {old!r}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
replace("preview/runtime.py", "OCR_BUNDLED = IN_SNAP or FROZEN", "OCR_BUNDLED = IN_SNAP or IN_FLATPAK or FROZEN")
replace("preview/instance.py", '    return os.path.join(base, "view")', '    if runtime.IN_FLATPAK:\n        base = os.path.join(base, "app", runtime.APP_ID)\n    return os.path.join(base, "view")')
replace("preview/updates.py", '    if runtime.IN_SNAP:\n        return "snap"', '    if runtime.IN_FLATPAK:\n        return "flatpak"\n    if runtime.IN_SNAP:\n        return "snap"')
replace("preview/updates.py", 'def _request(url, accept=None):\n', 'def _request(url, accept=None):\n    if runtime.IN_FLATPAK:\n        raise RuntimeError("Update through Flatpak, not the application.")\n')
replace("preview/updates.py", '    if os.environ.get("VIEW_NO_UPDATE_CHECK") or install_kind() == "snap":', '    if runtime.IN_FLATPAK or os.environ.get("VIEW_NO_UPDATE_CHECK") or install_kind() == "snap":')
