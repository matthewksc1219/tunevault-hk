import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

def test_parse_urls():
    assert app.parse_urls("https://a/1\nhttps://a/1\n# note\nhttps://a/2") == ["https://a/1", "https://a/2"]
    assert app.parse_urls("") == []

def test_sanitize_and_duration():
    assert app.sanitize('a/b:c*d?"e') == "a b c d e"
    assert app.fmt_duration(65) == "1:05"
    assert app.fmt_duration(3725) == "1:02:05"
    assert app.fmt_duration(None) == "—"

def test_flatten_and_dedupe():
    info = {"title": "Mix", "entries": [
        {"id": "x1", "title": "Song A", "uploader": "Singer", "duration": 200},
        {"id": "x1", "title": "Song A dup", "uploader": "Singer", "duration": 200},
        {"id": "x2", "title": "Song B", "artist": "Band", "duration": 180}]}
    tracks = app.dedupe_tracks(app.flatten_entries(info))
    assert [t["id"] for t in tracks] == ["x1", "x2"]
    assert tracks[0]["url"].endswith("watch?v=x1")
    assert tracks[0]["source"] == "Mix"

def test_build_cmd():
    s = dict(app.DEFAULTS, outdir="/tmp/music", lyrics="side", sponsor="remove",
             cookie="chrome", rate="2M")
    track = dict(id="x1", title="A", artist="B", url="https://youtube.com/watch?v=x1", source="Mix")
    cmd = app.build_cmd(s, track, "yt-dlp")
    joined = " ".join(cmd)
    for needle in ["--audio-format mp3", "--embed-thumbnail", "--download-archive",
                   "--write-subs", "--sponsorblock-remove all", "--cookies-from-browser chrome",
                   "--limit-rate 2M", "--continue"]:
        assert needle in joined, needle
    s2 = dict(s, fmt="original", lyrics="none", sponsor="off", cookie="none", rate="")
    joined2 = " ".join(app.build_cmd(s2, track, "yt-dlp"))
    assert "--audio-format" not in joined2 and "--write-subs" not in joined2

def test_library_export():
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "a.mp3").write_bytes(b"x" * 2048)
        (Path(d) / "sub").mkdir(); (Path(d) / "sub" / "b.flac").write_bytes(b"y")
        (Path(d) / "note.txt").write_text("hi")
        rows = app.scan_library(d)
        assert len(rows) == 2
        m3u = app.export_m3u(rows, str(Path(d) / "out.m3u"))
        assert "#EXTM3U" in Path(m3u).read_text(encoding="utf-8")
        csvf = app.export_csv(rows, str(Path(d) / "out.csv"))
        assert "a.mp3" in Path(csvf).read_text(encoding="utf-8-sig")

def test_i18n_complete():
    keys = set(app.I18N["zh-Hant"])
    for lang in ("zh-Hans", "en"):
        assert set(app.I18N[lang]) == keys, lang


def test_platform_paths():
    from pathlib import Path as P
    assert app.app_data_dir("darwin", "/Users/kenny") == P("/Users/kenny/Library/Application Support/TuneVaultHK")
    assert app.app_data_dir("win32", "C:/Users/kenny") == P("C:/Users/kenny/AppData/Roaming/TuneVaultHK")
    assert app.ui_font("darwin") == "PingFang TC"
    assert app.ui_font("win32") == "Microsoft JhengHei UI"

if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("ALL PASS")
