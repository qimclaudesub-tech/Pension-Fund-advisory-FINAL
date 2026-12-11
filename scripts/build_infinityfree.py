"""
Static copy of the site for InfinityFree (DECISIONS #68). InfinityFree serves only static files and PHP, so the
Python API (app.py) runs on Render and this copy calls it over the internet.

  python scripts/build_infinityfree.py --api https://pension-fund-evaluator.onrender.com

Writes deploy/infinityfree/htdocs/ (upload its CONTENT into htdocs/ on InfinityFree) and the same as
deploy/infinityfree/pfe-infinityfree.zip. Copies the committed build frontend/dist/ as it is (no Node.js needed),
writes config.js with the API address and .htaccess cache rules. Changes nothing in the app or its numbers.
The API address can also be changed later by editing htdocs/config.js on the server (no rebuild).
Steps for the whole deploy: deploy/infinityfree/README_RU.md.
"""

import argparse
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "frontend" / "dist"
OUT = ROOT / "deploy" / "infinityfree"

HTACCESS = """# Pension Fund Evaluator — static copy (scripts/build_infinityfree.py)
DirectoryIndex index.html
AddType font/woff2 .woff2
AddType image/svg+xml .svg
<IfModule mod_headers.c>
  # The page and the API address are always re-checked, so a new upload shows at once
  <FilesMatch "^(index\\.html|config\\.js)$">
    Header set Cache-Control "no-cache"
  </FilesMatch>
</IfModule>
"""
# Files in assets/ have a content hash in their name: they never change, so they can be cached for a year
ASSETS_HTACCESS = """<IfModule mod_headers.c>
  Header set Cache-Control "public, max-age=31536000, immutable"
</IfModule>
"""


def api_url(value: str) -> str:
    url = value.strip().rstrip("/")
    if not re.fullmatch(r"https?://[A-Za-z0-9.\-]+(:\d+)?(/[\w\-./]*)?", url):
        raise SystemExit(f"--api must be an address like https://your-app.onrender.com, not {value!r}")
    return url


def build(api: str, out: Path = OUT) -> Path:
    index = DIST / "index.html"
    if not index.is_file():
        raise SystemExit("frontend/dist/ is missing: run `npm run build` in frontend/ first")
    if "/config.js" not in index.read_text(encoding="utf-8"):
        raise SystemExit("frontend/dist/index.html does not load /config.js: rebuild the frontend (npm run build)")
    htdocs = out / "htdocs"
    if htdocs.exists():
        if out.resolve().parent != (ROOT / "deploy").resolve():      # never delete outside deploy/
            raise SystemExit(f"refusing to replace {htdocs}")
        shutil.rmtree(htdocs)
    shutil.copytree(DIST, htdocs)
    (htdocs / "config.js").write_text(
        "// Address of the Python API (Render). Edit this line if the address changes; no rebuild needed.\n"
        f'window.PFE_API = "{api}";\n', encoding="utf-8")
    (htdocs / ".htaccess").write_text(HTACCESS, encoding="utf-8")
    (htdocs / "assets" / ".htaccess").write_text(ASSETS_HTACCESS, encoding="utf-8")
    archive = out / "pfe-infinityfree.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(htdocs.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(htdocs).as_posix())
    return archive


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--api", required=True, help="address of the API on Render, e.g. https://your-app.onrender.com")
    p.add_argument("--out", default=str(OUT), help="output folder (default deploy/infinityfree)")
    args = p.parse_args()
    archive = build(api_url(args.api), Path(args.out))
    files = sum(1 for f in (Path(args.out) / "htdocs").rglob("*") if f.is_file())
    print(f"{Path(args.out) / 'htdocs'}: {files} files; archive {archive} ({archive.stat().st_size // 1024} KB)")
    print(f"API: {api_url(args.api)} — on Render set PFE_CORS_ORIGINS to your InfinityFree address(es)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
