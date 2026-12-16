"""Collect the engine files Vodou needs from a finished build.

Only files that also exist in the official PyQt6-WebEngine-Qt6 package are
taken, and they keep the same folder layout, so installing is a plain copy
over PyQt6/Qt6. Stops if any needed file is missing.

Usage: package_engine.py <install folder> <official wheel> <output folder>
"""
import shutil
import sys
import zipfile
from pathlib import Path

PREFIX = "PyQt6/Qt6/"


def wanted(name: str) -> bool:
    if ".debug." in name:
        return False
    if name.startswith("bin/"):
        return name.endswith((".dll", ".exe"))
    return name.startswith(("resources/", "translations/qtwebengine_locales/"))


def main() -> int:
    built, wheel, out = (Path(a) for a in sys.argv[1:4])
    with zipfile.ZipFile(wheel) as z:
        names = [n[len(PREFIX):] for n in z.namelist()
                 if n.startswith(PREFIX) and not n.endswith("/")]
    names = [n for n in names if wanted(n)]
    if "bin/Qt6WebEngineCore.dll" not in names:
        print("The official package does not look as expected")
        return 1
    missing = [n for n in names if not (built / n).is_file()]
    if missing:
        print("Missing from the build:", *missing, sep="\n  ")
        return 1
    for n in names:
        target = out / n
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built / n, target)
    size = sum((out / n).stat().st_size for n in names) / 1e6
    print(f"Packaged {len(names)} files, {size:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
