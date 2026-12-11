"""Deploy to InfinityFree + Render (DECISIONS #68): the API address of a static copy, CORS by environment only,
and the folder scripts/build_infinityfree.py writes. The local app (`python app.py`) must behave as before."""

import importlib.util
import zipfile

import pytest

from pfe import config


def _script():
    spec = importlib.util.spec_from_file_location("build_infinityfree", config.ROOT / "scripts" / "build_infinityfree.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_cors_origins_parsing_and_default_is_same_origin(monkeypatch):
    import app
    assert app.cors_origins("") == []
    assert app.cors_origins(" https://a.example/ , http://a.example ,") == ["https://a.example", "http://a.example"]
    monkeypatch.delenv("PFE_CORS_ORIGINS", raising=False)
    assert app.cors_origins() == []                      # local run: no cross-site access


def test_local_build_calls_its_own_server():
    """frontend/dist/config.js leaves the API address empty: `python app.py` and Render serve page and API together."""
    assert 'window.PFE_API = window.PFE_API || "";' in (config.ROOT / "frontend" / "dist" / "config.js").read_text(encoding="utf-8")
    index = (config.ROOT / "frontend" / "dist" / "index.html").read_text(encoding="utf-8")
    assert index.index('src="/config.js"') < index.index('type="module"')   # the address is set before the app starts


def test_api_url_validation():
    mod = _script()
    assert mod.api_url("https://pfe.onrender.com/") == "https://pfe.onrender.com"
    for bad in ("pfe.onrender.com", "javascript:alert(1)", 'https://x.com";alert(1);"'):
        with pytest.raises(SystemExit):
            mod.api_url(bad)


def test_build_writes_htdocs_config_htaccess_and_zip(tmp_path):
    mod = _script()
    archive = mod.build("https://pfe.onrender.com", tmp_path / "out")
    htdocs = tmp_path / "out" / "htdocs"
    assert (htdocs / "config.js").read_text(encoding="utf-8").endswith('window.PFE_API = "https://pfe.onrender.com";\n')
    assert (htdocs / "index.html").is_file() and (htdocs / "favicon.svg").is_file() and (htdocs / "logos").is_dir()
    assert "DirectoryIndex index.html" in (htdocs / ".htaccess").read_text(encoding="utf-8")
    assert "immutable" in (htdocs / "assets" / ".htaccess").read_text(encoding="utf-8")
    names = set(zipfile.ZipFile(archive).namelist())
    assert {"index.html", "config.js", ".htaccess", "assets/.htaccess"} <= names
    assert not any(n.startswith("htdocs/") for n in names)   # unzip straight into InfinityFree's htdocs/
