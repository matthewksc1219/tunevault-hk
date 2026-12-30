#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
樂庫通 TuneVault HK v1.1.1
更強版音樂播放清單下載器（桌面版，Windows / macOS / Linux）
- 只用 yt-dlp + FFmpeg 官方工具，本程式不繞過 DRM、不破解付費牆。
- 請只下載你有權保存的內容（自己的作品、公版、已獲授權或平台允許下載的內容）。
- 冇廣告、資料只存裝置、Key/Cookie 不上傳。
"""
import csv, json, os, queue, re, shutil, subprocess, sys, threading, time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

APP_NAME = "樂庫通 TuneVault HK"
VERSION = "1.1.1"
def app_data_dir(platform=None, home=None):
    """Native per-OS settings folder (macOS: ~/Library/Application Support)."""
    platform = platform or sys.platform
    home = Path(home or Path.home())
    legacy = home / ".tunevault-hk"
    if legacy.exists():
        return legacy
    if platform == "darwin":
        return home / "Library" / "Application Support" / "TuneVaultHK"
    if platform == "win32":
        return home / "AppData" / "Roaming" / "TuneVaultHK"
    return legacy

def ui_font(platform=None):
    platform = platform or sys.platform
    return {"darwin": "PingFang TC", "win32": "Microsoft JhengHei UI"}.get(platform, "Noto Sans CJK TC")

HOME_DIR = app_data_dir()
SETTINGS_FILE = HOME_DIR / "settings.json"
HISTORY_FILE = HOME_DIR / "history.json"
# When packaged (PyInstaller .app/.exe), tools live beside the executable / in user data.
_BASE = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
TOOLS_DIR = _BASE / "tools" if os.access(_BASE, os.W_OK) else HOME_DIR / "tools"

# ---------------------------------------------------------------- i18n
I18N = {
 "zh-Hant": dict(app="樂庫通 TuneVault HK", tagline="多清單佇列・續傳跳過・封面標籤歌詞・資料庫管理",
   tab_dl="⬇ 下載", tab_lib="🎵 資料庫", tab_tools="🧰 工具與說明",
   urls="清單／歌曲網址（可貼多條，一行一條；支援播放清單、專輯、單曲、頻道）",
   paste="貼上", read="讀取清單", clear="清空", import_txt="匯入 .txt",
   filter="搜尋篩選", sel_all="全選", sel_none="全不選", sel_inv="反選", dedupe="去重複",
   col_sel="選", col_no="#", col_title="曲名", col_artist="演出者／上傳者", col_dur="長度", col_status="狀態", col_src="來源清單",
   outdir="輸出目錄", browse="瀏覽…", open_folder="開啟資料夾",
   fmt="音訊格式", quality="音質", parallel="同時下載", preset="情境預設",
   embed_cover="嵌入封面", embed_meta="嵌入標籤", skip_done="跳過已下載",
   verify="下載後 FFprobe 驗證", normalize="響度標準化 -16 LUFS", chapters="按章節分拆",
   lyrics="歌詞／字幕", sponsor="SponsorBlock", folder_mode="資料夾方式", filename="檔名格式",
   cookie="登入 Cookie", cookie_file="選 cookies.txt", rate="限速(2M)", retries="重試次數",
   tag_artist="覆寫演出者", tag_album="覆寫專輯", tag_genre="覆寫類型", sync_h="自動同步(小時)",
   start="▶ 開始下載", cancel="■ 停止（保留續傳）", retry_failed="↻ 重試失敗",
   general="一般模式", advanced="進階模式", font="字體", contrast="高對比",
   ready="準備就緒", reading="讀取清單中…", downloading="下載中", done="完成", failed="失敗",
   skipped="已跳過", waiting="等待", cancelled="已停止",
   lib_scan="掃描資料庫", lib_export_m3u="匯出 M3U", lib_export_csv="匯出 CSV", lib_play="播放選取",
   tools_check="檢查工具版本", tools_update="下載／更新 yt-dlp", legal="使用界線",
   hint_select="撳 ☑/☐ 逐首揀；冇揀 = 下載全部",
   no_ytdlp="找不到 yt-dlp：請到「工具與說明」一鍵下載，或自行安裝後重開。",
   tracks_found="共 {n} 首（已選 {s} 首，總長 {d}）",
   progress="已完成 {done}/{total} 首・失敗 {fail}・已用 {elapsed}",
   preset_mobile="手機慳位 MP3 128k", preset_collect="收藏高音質 MP3 VBR最佳",
   preset_original="原音保留（不轉檔）", preset_lossless="無損封裝 FLAC（來源有損不會變真無損）",
   preset_podcast="播客／講座 OPUS 細檔",
   lyr_none="不要", lyr_side="另存 .srt 歌詞檔", lyr_embed="嵌入歌詞（如格式支援）",
   sp_off="關閉", sp_remove="移除贊助段落", sp_mark="只標記不移除",
   fold_playlist="每清單一資料夾", fold_artist="演出者／專輯", fold_flat="全部同一資料夾",
   name_std="演出者 - 曲名 [ID]", name_title="曲名 [ID]", name_num="序號. 演出者 - 曲名",
   cookie_none="不使用", legal_text="只下載你有權保存的內容（自己的作品、公版、已獲授權或平台允許者）。本程式不繞過 DRM、不破解付費牆；私人清單請用你自己帳戶的 Cookie。FLAC 由有損來源轉換不會變真無損。請遵守平台條款與版權法。",
   lib_hint="掃描輸出目錄，列出已下載音樂；可匯出播放清單俾手機／車機用。",
   update_ok="yt-dlp 已更新到 tools 資料夾。", update_fail="更新失敗：{e}",
 ),
 "zh-Hans": dict(app="乐库通 TuneVault HK", tagline="多清单队列・续传跳过・封面标签歌词・资料库管理",
   tab_dl="⬇ 下载", tab_lib="🎵 资料库", tab_tools="🧰 工具与说明",
   urls="清单／歌曲网址（可贴多条，一行一条；支持播放清单、专辑、单曲、频道）",
   paste="贴上", read="读取清单", clear="清空", import_txt="导入 .txt",
   filter="搜索筛选", sel_all="全选", sel_none="全不选", sel_inv="反选", dedupe="去重复",
   col_sel="选", col_no="#", col_title="曲名", col_artist="演出者／上传者", col_dur="长度", col_status="状态", col_src="来源清单",
   outdir="输出目录", browse="浏览…", open_folder="开启文件夹",
   fmt="音频格式", quality="音质", parallel="同时下载", preset="情境预设",
   embed_cover="嵌入封面", embed_meta="嵌入标签", skip_done="跳过已下载",
   verify="下载后 FFprobe 验证", normalize="响度标准化 -16 LUFS", chapters="按章节分拆",
   lyrics="歌词／字幕", sponsor="SponsorBlock", folder_mode="文件夹方式", filename="档名格式",
   cookie="登录 Cookie", cookie_file="选 cookies.txt", rate="限速(2M)", retries="重试次数",
   tag_artist="覆写演出者", tag_album="覆写专辑", tag_genre="覆写类型", sync_h="自动同步(小时)",
   start="▶ 开始下载", cancel="■ 停止（保留续传）", retry_failed="↻ 重试失败",
   general="一般模式", advanced="进阶模式", font="字体", contrast="高对比",
   ready="准备就绪", reading="读取清单中…", downloading="下载中", done="完成", failed="失败",
   skipped="已跳过", waiting="等待", cancelled="已停止",
   lib_scan="扫描资料库", lib_export_m3u="导出 M3U", lib_export_csv="导出 CSV", lib_play="播放选取",
   tools_check="检查工具版本", tools_update="下载／更新 yt-dlp", legal="使用界线",
   hint_select="点 ☑/☐ 逐首选；没选 = 下载全部",
   no_ytdlp="找不到 yt-dlp：请到「工具与说明」一键下载，或自行安装后重开。",
   tracks_found="共 {n} 首（已选 {s} 首，总长 {d}）",
   progress="已完成 {done}/{total} 首・失败 {fail}・已用 {elapsed}",
   preset_mobile="手机省位 MP3 128k", preset_collect="收藏高音质 MP3 VBR最佳",
   preset_original="原音保留（不转档）", preset_lossless="无损封装 FLAC（来源有损不会变真无损）",
   preset_podcast="播客／讲座 OPUS 小档",
   lyr_none="不要", lyr_side="另存 .srt 歌词档", lyr_embed="嵌入歌词（如格式支持）",
   sp_off="关闭", sp_remove="移除赞助段落", sp_mark="只标记不移除",
   fold_playlist="每清单一文件夹", fold_artist="演出者／专辑", fold_flat="全部同一文件夹",
   name_std="演出者 - 曲名 [ID]", name_title="曲名 [ID]", name_num="序号. 演出者 - 曲名",
   cookie_none="不使用", legal_text="只下载你有权保存的内容（自己的作品、公版、已获授权或平台允许者）。本程式不绕过 DRM、不破解付费墙；私人清单请用你自己账户的 Cookie。FLAC 由有损来源转换不会变真无损。请遵守平台条款与版权法。",
   lib_hint="扫描输出目录，列出已下载音乐；可导出播放清单给手机／车机用。",
   update_ok="yt-dlp 已更新到 tools 文件夹。", update_fail="更新失败：{e}",
 ),
 "en": dict(app="TuneVault HK", tagline="Multi-playlist queue · resume & skip · cover/tags/lyrics · library manager",
   tab_dl="⬇ Download", tab_lib="🎵 Library", tab_tools="🧰 Tools & Help",
   urls="Playlist / track URLs (paste many, one per line; playlist, album, single, channel)",
   paste="Paste", read="Read list", clear="Clear", import_txt="Import .txt",
   filter="Filter", sel_all="Select all", sel_none="Select none", sel_inv="Invert", dedupe="Dedupe",
   col_sel="✓", col_no="#", col_title="Title", col_artist="Artist / Uploader", col_dur="Length", col_status="Status", col_src="Source list",
   outdir="Output folder", browse="Browse…", open_folder="Open folder",
   fmt="Audio format", quality="Quality", parallel="Parallel", preset="Preset",
   embed_cover="Embed cover", embed_meta="Embed tags", skip_done="Skip downloaded",
   verify="Verify with FFprobe", normalize="Loudness normalize -16 LUFS", chapters="Split by chapters",
   lyrics="Lyrics / subs", sponsor="SponsorBlock", folder_mode="Folder layout", filename="Filename",
   cookie="Login cookie", cookie_file="Choose cookies.txt", rate="Rate (2M)", retries="Retries",
   tag_artist="Override artist", tag_album="Override album", tag_genre="Override genre", sync_h="Auto-sync (h)",
   start="▶ Start download", cancel="■ Stop (keep resume)", retry_failed="↻ Retry failed",
   general="Simple mode", advanced="Advanced mode", font="Font", contrast="High contrast",
   ready="Ready", reading="Reading list…", downloading="Downloading", done="Done", failed="Failed",
   skipped="Skipped", waiting="Waiting", cancelled="Stopped",
   lib_scan="Scan library", lib_export_m3u="Export M3U", lib_export_csv="Export CSV", lib_play="Play selected",
   tools_check="Check tool versions", tools_update="Download / update yt-dlp", legal="Usage boundary",
   hint_select="Click ☑/☐ per track; none = all",
   no_ytdlp="yt-dlp not found: one-click download in Tools & Help, or install it and restart.",
   tracks_found="{n} tracks ({s} selected, total {d})",
   progress="{done}/{total} done · {fail} failed · elapsed {elapsed}",
   preset_mobile="Phone saver MP3 128k", preset_collect="Collection MP3 VBR best",
   preset_original="Keep original (no conversion)", preset_lossless="FLAC wrap (lossy source stays lossy)",
   preset_podcast="Podcast / talk OPUS small",
   lyr_none="None", lyr_side="Save .srt lyrics file", lyr_embed="Embed lyrics (if supported)",
   sp_off="Off", sp_remove="Remove sponsor segments", sp_mark="Mark only",
   fold_playlist="Folder per playlist", fold_artist="Artist / Album", fold_flat="All in one folder",
   name_std="Artist - Title [ID]", name_title="Title [ID]", name_num="No. Artist - Title",
   cookie_none="None", legal_text="Only download content you have the right to keep (your own work, public domain, licensed, or platform-allowed). This app does not bypass DRM or paywalls; use your own account cookie for private lists. FLAC converted from a lossy source is not true lossless. Follow platform terms and copyright law.",
   lib_hint="Scan the output folder and list downloaded music; export playlists for phone / car player.",
   update_ok="yt-dlp updated into the tools folder.", update_fail="Update failed: {e}",
 ),
}

DEFAULTS = dict(lang="zh-Hant", mode="general", font_size=12, contrast=False,
    outdir=str(Path.home() / "Music" / "TuneVault"), fmt="mp3", quality="0", parallel=3,
    embed_cover=True, embed_meta=True, skip_done=True, verify=True, normalize=False,
    chapters=False, lyrics="side", sponsor="off", folder_mode="playlist", filename="std",
    cookie="none", cookie_file="", rate="", retries=5,
    tag_artist="", tag_album="", tag_genre="", sync_h=0, preset="collect")

FORMATS = ["mp3", "m4a", "opus", "flac", "ogg", "wav", "aac", "original"]
QUALITIES = ["0", "2", "5", "320K", "256K", "192K", "160K", "128K", "96K", "64K"]
AUDIO_EXTS = {".mp3", ".m4a", ".opus", ".flac", ".ogg", ".wav", ".aac", ".webm"}

# ---------------------------------------------------------------- core (testable)
def parse_urls(text):
    """Extract URLs / ytsearch terms, one per line, deduped, order kept."""
    out, seen = [], set()
    for line in (text or "").splitlines():
        line = line.strip().strip(",")
        if not line or line.startswith("#"):
            continue
        for tok in re.findall(r"https?://[^\s]+|ytsearch\d*:[^\n]+", line) or [line]:
            tok = tok.strip()
            if tok and tok not in seen:
                seen.add(tok); out.append(tok)
    return out

def sanitize(name, limit=120):
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", str(name or "")).strip(" .")
    name = re.sub(r"\s+", " ", name)
    return (name[:limit].rstrip(" .") or "Untitled")

def fmt_duration(sec):
    try: sec = int(float(sec))
    except Exception: return "—"
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def dedupe_tracks(tracks):
    seen, out = set(), []
    for t in tracks:
        key = t.get("id") or t.get("url")
        if key in seen: continue
        seen.add(key); out.append(t)
    return out

def flatten_entries(info, source_title=""):
    """yt-dlp -J output -> flat track dicts."""
    tracks = []
    if not isinstance(info, dict):
        return tracks
    title = info.get("title") or source_title
    entries = info.get("entries")
    if entries is None:
        entries = [info]
    for e in entries:
        if not e: continue
        if e.get("entries") is not None:
            tracks += flatten_entries(e, title); continue
        vid = e.get("id") or ""
        url = e.get("webpage_url") or e.get("url") or ""
        if url and not url.startswith("http") and vid:
            url = f"https://www.youtube.com/watch?v={vid}"
        if not url and vid:
            url = f"https://www.youtube.com/watch?v={vid}"
        tracks.append(dict(id=vid, title=e.get("title") or vid or url,
            artist=e.get("artist") or e.get("uploader") or e.get("channel") or "",
            duration=e.get("duration"), url=url, source=title,
            playlist_index=e.get("playlist_index"), selected=True, status="waiting"))
    return tracks

def find_tool(name):
    local = TOOLS_DIR / (name + (".exe" if os.name == "nt" else ""))
    if local.exists(): return str(local)
    found = shutil.which(name)
    if found: return found
    extra = [Path("/opt/homebrew/bin") / name, Path("/usr/local/bin") / name,
             Path.home() / ".local" / "bin" / name]
    if getattr(sys, "_MEIPASS", None):
        extra.insert(0, Path(sys._MEIPASS) / "tools" / (name + (".exe" if os.name == "nt" else "")))
    for cand in extra:
        if cand.exists(): return str(cand)
    return None

def tool_version(path):
    if not path: return "—"
    try:
        r = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=15)
        return (r.stdout or r.stderr).strip().splitlines()[0][:80] if (r.stdout or r.stderr).strip() else "?"
    except Exception as e:
        return f"error: {e}"

def output_template(s, track):
    name = {"std": "%(artist,uploader)s - %(title)s [%(id)s]",
            "title": "%(title)s [%(id)s]",
            "num": "%(playlist_index)03d. %(artist,uploader)s - %(title)s"}.get(s["filename"],
            "%(artist,uploader)s - %(title)s [%(id)s]")
    folder = {"playlist": sanitize(track.get("source") or "Downloads"),
              "artist": "%(artist,uploader)s/%(album,playlist_title)s",
              "flat": ""}.get(s["folder_mode"], "")
    parts = [s["outdir"]] + ([folder] if folder else []) + [name + ".%(ext)s"]
    return os.path.join(*parts)

def build_cmd(s, track, ytdlp):
    cmd = [ytdlp, "--ignore-errors", "--continue", "--no-playlist", "--windows-filenames",
           "--retries", str(s["retries"]), "--fragment-retries", str(s["retries"]),
           "--concurrent-fragments", "4", "--print", "after_move:filepath",
           "-f", "bestaudio/best", "-o", output_template(s, track)]
    if s["fmt"] != "original":
        cmd += ["-x", "--audio-format", s["fmt"], "--audio-quality", str(s["quality"])]
    if s["embed_cover"]:
        cmd += ["--embed-thumbnail", "--convert-thumbnails", "jpg"]
    if s["embed_meta"]:
        cmd += ["--embed-metadata"]
    if s["skip_done"]:
        cmd += ["--download-archive", os.path.join(s["outdir"], ".tunevault-archive.txt")]
    if s["lyrics"] in ("side", "embed"):
        cmd += ["--write-subs", "--write-auto-subs", "--sub-langs", "zh.*,en.*", "--convert-subs", "srt"]
        if s["lyrics"] == "embed":
            cmd += ["--embed-subs"]
    if s["sponsor"] == "remove":
        cmd += ["--sponsorblock-remove", "all"]
    elif s["sponsor"] == "mark":
        cmd += ["--sponsorblock-mark", "all"]
    if s["chapters"]:
        cmd += ["--split-chapters"]
    if s["normalize"] and s["fmt"] != "original":
        cmd += ["--postprocessor-args", "ExtractAudio:-af loudnorm=I=-16:TP=-1.5:LRA=11"]
    if s["rate"].strip():
        cmd += ["--limit-rate", s["rate"].strip()]
    if s["cookie"] in ("chrome", "edge", "firefox", "brave", "opera"):
        cmd += ["--cookies-from-browser", s["cookie"]]
    elif s["cookie"] == "file" and s["cookie_file"]:
        cmd += ["--cookies", s["cookie_file"]]
    ffmpeg = find_tool("ffmpeg")
    if ffmpeg:
        cmd += ["--ffmpeg-location", str(Path(ffmpeg).parent)]
    cmd.append(track["url"])
    return cmd

def apply_tag_overrides(s, filepath):
    """Rewrite artist/album/genre tags with ffmpeg (no re-encode)."""
    tags = {k: s[f"tag_{k}"].strip() for k in ("artist", "album", "genre") if s.get(f"tag_{k}", "").strip()}
    ffmpeg = find_tool("ffmpeg")
    if not tags or not ffmpeg or not filepath or not os.path.exists(filepath):
        return False
    tmp = filepath + ".tagtmp" + Path(filepath).suffix
    cmd = [ffmpeg, "-y", "-v", "error", "-i", filepath, "-map", "0", "-c", "copy"]
    for k, v in tags.items():
        cmd += ["-metadata", f"{k}={v}"]
    cmd.append(tmp)
    try:
        subprocess.run(cmd, check=True, timeout=120)
        os.replace(tmp, filepath); return True
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        return False

def verify_audio(filepath):
    ffprobe = find_tool("ffprobe")
    if not ffprobe or not filepath or not os.path.exists(filepath):
        return None
    try:
        r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", filepath], capture_output=True, text=True, timeout=30)
        return float(r.stdout.strip()) > 0
    except Exception:
        return False

def scan_library(outdir):
    rows = []
    root = Path(outdir)
    if not root.exists(): return rows
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in AUDIO_EXTS:
            rows.append(dict(path=str(p), name=p.name, folder=str(p.parent.relative_to(root)),
                             size_mb=round(p.stat().st_size / 1048576, 2)))
    return rows

def export_m3u(rows, dest):
    with open(dest, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for r in rows:
            f.write(f"#EXTINF:-1,{Path(r['path']).stem}\n{r['path']}\n")
    return dest

def export_csv(rows, dest):
    with open(dest, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["name", "folder", "size_mb", "path"])
        for r in rows: w.writerow([r["name"], r["folder"], r["size_mb"], r["path"]])
    return dest

def load_settings():
    s = dict(DEFAULTS)
    try:
        if SETTINGS_FILE.exists():
            s.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception: pass
    return s

def save_settings(s):
    try:
        HOME_DIR.mkdir(parents=True, exist_ok=True)
        SETTINGS_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception: pass

def append_history(entry):
    try:
        HOME_DIR.mkdir(parents=True, exist_ok=True)
        hist = []
        if HISTORY_FILE.exists():
            hist = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        hist.append(entry); hist = hist[-500:]
        HISTORY_FILE.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception: pass

PRESETS = {
 "mobile":   dict(fmt="mp3", quality="128K", parallel=4),
 "collect":  dict(fmt="mp3", quality="0", parallel=3),
 "original": dict(fmt="original", quality="0", parallel=3),
 "lossless": dict(fmt="flac", quality="0", parallel=2),
 "podcast":  dict(fmt="opus", quality="64K", parallel=4),
}

# ---------------------------------------------------------------- GUI
def run_gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    s = load_settings()
    root = tk.Tk()
    root.title(f"{APP_NAME} v{VERSION}")
    root.geometry("1240x880"); root.minsize(900, 640)

    state = dict(tracks=[], lib=[], running=False, cancel=False, procs=set(),
                 done=0, fail=0, total=0, started=0, sync_job=None)
    q = queue.Queue()
    vars_ = {}
    widgets = {"labels": []}  # (widget, i18n_key)

    def T(key, **kw):
        txt = I18N[s["lang"]].get(key, key)
        return txt.format(**kw) if kw else txt

    def label(parent, key, **kw):
        w = ttk.Label(parent, text=T(key), **kw); widgets["labels"].append((w, key)); return w

    def button(parent, key, cmd, **kw):
        w = ttk.Button(parent, text=T(key), command=cmd, **kw); widgets["labels"].append((w, key)); return w

    def apply_style():
        style = ttk.Style()
        try: style.theme_use("aqua" if sys.platform == "darwin" else "clam")
        except Exception: pass
        fs = int(s["font_size"])
        if s.get("mode") == "general":
            fs = max(fs, 14)
        bg, fg, acc = ("#111111", "#ffffff", "#ffd54f") if s["contrast"] else ("#f4f7f5", "#17352b", "#0e7c61")
        root.configure(bg=bg)
        style.configure(".", font=(ui_font(), fs), background=bg, foreground=fg)
        style.configure("TButton", padding=(10, 6))
        style.configure("Accent.TButton", background=acc, foreground="#ffffff" if not s["contrast"] else "#111111",
                        font=(ui_font(), fs + 2, "bold"), padding=(16, 10))
        style.configure("Treeview", rowheight=fs + 14)
        style.configure("TLabelframe.Label", foreground=acc, font=(ui_font(), fs, "bold"))
        for key in ("url_text", "log_box"):
            if key in widgets:
                try: widgets[key].configure(font=("Consolas", fs))
                except Exception: pass

    # ---- top bar
    top = ttk.Frame(root, padding=8); top.pack(fill="x")
    title = ttk.Label(top, text=f"🎵 {T('app')}  v{VERSION}",
                      font=(ui_font(), 17, "bold")); title.pack(side="left")
    widgets["title"] = title
    tag = ttk.Label(top, text=T("tagline")); tag.pack(side="left", padx=12); widgets["labels"].append((tag, "tagline"))

    def refresh_lang():
        for w, key in widgets["labels"]:
            try: w.configure(text=T(key))
            except Exception: pass
        title.configure(text=f"🎵 {T('app')}  v{VERSION}")
        for tab, key in [(tab_dl, "tab_dl"), (tab_lib, "tab_lib"), (tab_tools, "tab_tools")]:
            nb.tab(tab, text=T(key))
        for col, key in [("sel","col_sel"),("no","col_no"),("title","col_title"),("artist","col_artist"),
                         ("dur","col_dur"),("status","col_status"),("src","col_src")]:
            tree.heading(col, text=T(key))
        refresh_combo_labels(); update_summary(); log(T("ready"))

    LANG_NAMES = {"zh-Hant": "繁體中文", "zh-Hans": "简体中文", "en": "English"}
    lang_var = tk.StringVar(value=LANG_NAMES.get(s["lang"], "繁體中文"))
    ttk.Combobox(top, textvariable=lang_var, values=list(LANG_NAMES.values()),
                 state="readonly", width=11).pack(side="right")
    def _set_lang(*_):
        code = next((k for k, v in LANG_NAMES.items() if v == lang_var.get()), "zh-Hant")
        if code != s["lang"]:
            s.update(lang=code); save_settings(s); refresh_lang()
    lang_var.trace_add("write", _set_lang)

    mode_var = tk.StringVar(value=s["mode"])
    def set_mode():
        s["mode"] = mode_var.get(); save_settings(s); apply_style()
        if s["mode"] == "general": adv_frame.pack_forget()
        else: adv_frame.pack(fill="x", padx=8, pady=4, before=action_frame)
    for val, key in [("general", "general"), ("advanced", "advanced")]:
        rb = ttk.Radiobutton(top, text=T(key), value=val, variable=mode_var, command=set_mode)
        rb.pack(side="right", padx=2); widgets["labels"].append((rb, key))

    font_var = tk.IntVar(value=int(s["font_size"]))
    label(top, "font").pack(side="right", padx=(8, 2))
    ttk.Spinbox(top, from_=10, to=20, width=4, textvariable=font_var,
                command=lambda: (s.update(font_size=font_var.get()), save_settings(s), apply_style())).pack(side="right")
    contrast_var = tk.BooleanVar(value=bool(s["contrast"]))
    cb = ttk.Checkbutton(top, text=T("contrast"), variable=contrast_var,
        command=lambda: (s.update(contrast=contrast_var.get()), save_settings(s), apply_style()))
    cb.pack(side="right", padx=6); widgets["labels"].append((cb, "contrast"))

    nb = ttk.Notebook(root); nb.pack(fill="both", expand=True, padx=8, pady=4)
    tab_dl, tab_lib, tab_tools = ttk.Frame(nb), ttk.Frame(nb), ttk.Frame(nb)
    nb.add(tab_dl, text=T("tab_dl")); nb.add(tab_lib, text=T("tab_lib")); nb.add(tab_tools, text=T("tab_tools"))

    # ---- download tab: URLs
    url_frame = ttk.LabelFrame(tab_dl, text=T("urls"), padding=8); url_frame.pack(fill="x", padx=8, pady=6)
    widgets["labels"].append((url_frame, "urls"))
    url_text = tk.Text(url_frame, height=2, font=("Consolas", 12)); url_text.pack(fill="x"); widgets["url_text"] = url_text
    url_btns = ttk.Frame(url_frame); url_btns.pack(fill="x", pady=(6, 0))
    button(url_btns, "paste", lambda: (url_text.insert("end", root.clipboard_get() + "\n"))).pack(side="left", padx=2)
    button(url_btns, "read", lambda: read_lists()).pack(side="left", padx=2)
    button(url_btns, "clear", lambda: url_text.delete("1.0", "end")).pack(side="left", padx=2)
    def import_txt():
        p = filedialog.askopenfilename(filetypes=[("Text", "*.txt *.m3u"), ("All", "*.*")])
        if p: url_text.insert("end", Path(p).read_text(encoding="utf-8", errors="ignore") + "\n")
    button(url_btns, "import_txt", import_txt).pack(side="left", padx=2)
    summary = ttk.Label(url_btns, text=""); summary.pack(side="right")

    # ---- track table
    tbl = ttk.Frame(tab_dl, padding=(8, 0)); tbl.pack(fill="both", expand=True)
    filt = ttk.Frame(tbl); filt.pack(fill="x", pady=4)
    label(filt, "filter").pack(side="left")
    filter_var = tk.StringVar(); ttk.Entry(filt, textvariable=filter_var, width=28).pack(side="left", padx=4)
    filter_var.trace_add("write", lambda *_: render_tracks())
    for key, fn in [("sel_all", lambda: set_selected(True)), ("sel_none", lambda: set_selected(False)),
                    ("sel_inv", lambda: invert_selected()), ("dedupe", lambda: do_dedupe())]:
        button(filt, key, fn).pack(side="left", padx=2)
    hint = ttk.Label(filt, text=T("hint_select")); hint.pack(side="right"); widgets["labels"].append((hint, "hint_select"))

    cols = ("sel", "no", "title", "artist", "dur", "status", "src")
    tree = ttk.Treeview(tbl, columns=cols, show="headings", selectmode="extended", height=5)
    widths = dict(sel=42, no=48, title=460, artist=210, dur=70, status=110, src=200)
    for c in cols:
        tree.heading(c, text=T("col_" + c)); tree.column(c, width=widths[c], anchor="center" if c in ("sel","no","dur","status") else "w")
    tree.pack(fill="both", expand=True, side="left")
    sb = ttk.Scrollbar(tbl, orient="vertical", command=tree.yview); sb.pack(side="right", fill="y")
    tree.configure(yscrollcommand=sb.set)

    def visible_tracks():
        f = filter_var.get().strip().lower()
        return [t for t in state["tracks"] if not f or f in (t["title"] + t["artist"] + t["source"]).lower()]

    def render_tracks():
        tree.delete(*tree.get_children())
        for i, t in enumerate(visible_tracks(), 1):
            tree.insert("", "end", iid=str(id(t)), values=(
                "☑" if t["selected"] else "☐", i, t["title"], t["artist"],
                fmt_duration(t["duration"]), T(t["status"]) if t["status"] in I18N[s["lang"]] else t["status"],
                t["source"]))
        update_summary()

    def update_summary():
        sel = [t for t in state["tracks"] if t["selected"]]
        total = sum(t["duration"] or 0 for t in state["tracks"])
        summary.configure(text=T("tracks_found", n=len(state["tracks"]), s=len(sel), d=fmt_duration(total)))

    def track_by_iid(iid):
        return next((t for t in state["tracks"] if str(id(t)) == iid), None)

    def on_tree_click(ev):
        iid = tree.identify_row(ev.y); col = tree.identify_column(ev.x)
        if iid and col == "#1":
            t = track_by_iid(iid)
            if t: t["selected"] = not t["selected"]; render_tracks()
    tree.bind("<Button-1>", on_tree_click)
    def set_selected(v):
        for t in visible_tracks(): t["selected"] = v
        render_tracks()
    def invert_selected():
        for t in visible_tracks(): t["selected"] = not t["selected"]
        render_tracks()
    def do_dedupe():
        before = len(state["tracks"]); state["tracks"] = dedupe_tracks(state["tracks"])
        log(f"dedupe: {before} → {len(state['tracks'])}"); render_tracks()

    # ---- settings
    set_frame = ttk.LabelFrame(tab_dl, text="⚙", padding=8); set_frame.pack(fill="x", padx=8, pady=4)
    def var(name, kind=tk.StringVar):
        v = kind(value=s[name]); vars_[name] = v
        v.trace_add("write", lambda *_: (s.update({name: v.get()}), save_settings(s)))
        return v
    row = ttk.Frame(set_frame); row.pack(fill="x", pady=2)
    label(row, "outdir").pack(side="left")
    ttk.Entry(row, textvariable=var("outdir")).pack(side="left", fill="x", expand=True, padx=4)
    button(row, "browse", lambda: vars_["outdir"].set(filedialog.askdirectory() or s["outdir"])).pack(side="left", padx=2)
    button(row, "open_folder", lambda: open_path(s["outdir"])).pack(side="left", padx=2)

    row = ttk.Frame(set_frame); row.pack(fill="x", pady=2)
    label(row, "preset").pack(side="left")
    preset_var = var("preset")
    preset_box = ttk.Combobox(row, state="readonly", width=27); preset_box.pack(side="left", padx=4)
    def apply_preset(_=None):
        key = preset_keys[preset_box.current()] if preset_box.current() >= 0 else "collect"
        s["preset"] = key; s.update(PRESETS[key]); save_settings(s)
        vars_["fmt"].set(s["fmt"]); vars_["quality"].set(s["quality"]); vars_["parallel"].set(s["parallel"])
    preset_box.bind("<<ComboboxSelected>>", apply_preset)
    label(row, "fmt").pack(side="left", padx=(10, 2))
    ttk.Combobox(row, textvariable=var("fmt"), values=FORMATS, state="readonly", width=10).pack(side="left")
    label(row, "quality").pack(side="left", padx=(10, 2))
    ttk.Combobox(row, textvariable=var("quality"), values=QUALITIES, state="readonly", width=8).pack(side="left")
    label(row, "parallel").pack(side="left", padx=(10, 2))
    ttk.Spinbox(row, from_=1, to=8, width=4, textvariable=var("parallel", tk.IntVar)).pack(side="left")
    for key in ("embed_cover", "embed_meta", "skip_done"):
        c = ttk.Checkbutton(row, text=T(key), variable=var(key, tk.BooleanVar)); c.pack(side="left", padx=6)
        widgets["labels"].append((c, key))

    adv_frame = ttk.LabelFrame(tab_dl, text="🔧", padding=8)
    combo_defs = {}
    def adv_combo(parent, name, key, options):
        label(parent, key).pack(side="left", padx=(8, 2))
        box = ttk.Combobox(parent, state="readonly", width=19); box.pack(side="left")
        combo_defs[name] = (box, options)  # options: [(value, i18n_key)]
        box.bind("<<ComboboxSelected>>", lambda _e, n=name, b=box, o=options:
                 (s.update({n: o[b.current()][0]}), save_settings(s)))
        return box
    r1 = ttk.Frame(adv_frame); r1.pack(fill="x", pady=2)
    adv_combo(r1, "lyrics", "lyrics", [("none","lyr_none"),("side","lyr_side"),("embed","lyr_embed")])
    adv_combo(r1, "sponsor", "sponsor", [("off","sp_off"),("remove","sp_remove"),("mark","sp_mark")])
    adv_combo(r1, "folder_mode", "folder_mode", [("playlist","fold_playlist"),("artist","fold_artist"),("flat","fold_flat")])
    adv_combo(r1, "filename", "filename", [("std","name_std"),("title","name_title"),("num","name_num")])
    r2 = ttk.Frame(adv_frame); r2.pack(fill="x", pady=2)
    for key in ("verify", "normalize", "chapters"):
        c = ttk.Checkbutton(r2, text=T(key), variable=var(key, tk.BooleanVar)); c.pack(side="left", padx=6)
        widgets["labels"].append((c, key))
    label(r2, "cookie").pack(side="left", padx=(10, 2))
    ttk.Combobox(r2, textvariable=var("cookie"), state="readonly", width=10,
                 values=["none", "chrome", "edge", "firefox", "brave", "file"]).pack(side="left")
    button(r2, "cookie_file", lambda: vars_["cookie_file"].set(
        filedialog.askopenfilename(filetypes=[("cookies.txt", "*.txt")]) or s["cookie_file"])).pack(side="left", padx=4)
    vars_["cookie_file"] = tk.StringVar(value=s["cookie_file"])
    vars_["cookie_file"].trace_add("write", lambda *_: (s.update(cookie_file=vars_["cookie_file"].get()), save_settings(s)))
    r3 = ttk.Frame(adv_frame); r3.pack(fill="x", pady=2)
    for name, key, w in [("rate","rate",10),("tag_artist","tag_artist",16),("tag_album","tag_album",16),("tag_genre","tag_genre",12)]:
        label(r3, key).pack(side="left", padx=(8, 2))
        ttk.Entry(r3, textvariable=var(name), width=w).pack(side="left")
    label(r3, "retries").pack(side="left", padx=(8, 2))
    ttk.Spinbox(r3, from_=0, to=20, width=4, textvariable=var("retries", tk.IntVar)).pack(side="left")
    label(r3, "sync_h").pack(side="left", padx=(8, 2))
    ttk.Spinbox(r3, from_=0, to=168, width=5, textvariable=var("sync_h", tk.IntVar)).pack(side="left")

    preset_keys = ["mobile", "collect", "original", "lossless", "podcast"]
    def refresh_combo_labels():
        preset_box.configure(values=[T("preset_" + k) for k in preset_keys])
        preset_box.current(preset_keys.index(s.get("preset", "collect")) if s.get("preset") in preset_keys else 1)
        for name, (box, options) in combo_defs.items():
            box.configure(values=[T(k) for _v, k in options])
            vals = [v for v, _k in options]
            box.current(vals.index(s[name]) if s.get(name) in vals else 0)

    # ---- action + log
    action_frame = ttk.Frame(tab_dl, padding=(8, 4)); action_frame.pack(fill="x")
    start_btn = ttk.Button(action_frame, text=T("start"), style="Accent.TButton", command=lambda: start_download())
    start_btn.pack(side="left", padx=2); widgets["labels"].append((start_btn, "start"))
    button(action_frame, "cancel", lambda: cancel_download()).pack(side="left", padx=2)
    button(action_frame, "retry_failed", lambda: start_download(only_failed=True)).pack(side="left", padx=2)
    progress = ttk.Progressbar(action_frame, mode="determinate", length=260); progress.pack(side="left", padx=10)
    prog_label = ttk.Label(action_frame, text=T("ready")); prog_label.pack(side="left")
    log_box = tk.Text(tab_dl, height=4, font=("Consolas", 11), state="disabled"); widgets["log_box"] = log_box
    log_box.pack(fill="x", padx=8, pady=(2, 8))
    def log(msg):
        log_box.configure(state="normal"); log_box.insert("end", str(msg) + "\n")
        log_box.see("end"); log_box.configure(state="disabled")

    def open_path(p):
        Path(p).mkdir(parents=True, exist_ok=True)
        if os.name == "nt": os.startfile(p)
        elif sys.platform == "darwin": subprocess.Popen(["open", p])
        else: subprocess.Popen(["xdg-open", p])

    # ---- read / download workers
    def read_lists(auto_start=False):
        urls = parse_urls(url_text.get("1.0", "end"))
        ytdlp = find_tool("yt-dlp")
        if not urls: return
        if not ytdlp: messagebox.showwarning(APP_NAME, T("no_ytdlp")); return
        prog_label.configure(text=T("reading"))
        def work():
            all_tracks = []
            for u in urls:
                cmd = [ytdlp, "--flat-playlist", "--dump-single-json", "--ignore-errors", u]
                if s["cookie"] in ("chrome", "edge", "firefox", "brave"):
                    cmd[1:1] = ["--cookies-from-browser", s["cookie"]]
                elif s["cookie"] == "file" and s["cookie_file"]:
                    cmd[1:1] = ["--cookies", s["cookie_file"]]
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                    info = json.loads(r.stdout)
                    got = flatten_entries(info)
                    all_tracks += got; q.put(("log", f"{u} → {len(got)}"))
                except Exception as e:
                    q.put(("log", f"✗ {u}: {e}"))
            q.put(("tracks", dedupe_tracks(all_tracks)))
            if auto_start: q.put(("autostart", None))
        threading.Thread(target=work, daemon=True).start()

    def download_one(track):
        if state["cancel"]: track["status"] = "cancelled"; return
        track["status"] = "downloading"; q.put(("render", None))
        cmd = build_cmd(s, track, find_tool("yt-dlp"))
        filepath = None
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                    text=True, bufsize=1)
            state["procs"].add(proc)
            for line in proc.stdout:
                line = line.rstrip()
                if line and os.path.isabs(line) and Path(line).suffix.lower() in AUDIO_EXTS:
                    filepath = line
                elif "[download]" in line and "%" in line:
                    m = re.search(r"([\d.]+)%", line)
                    if m: track["status"] = f"{m.group(1)}%"; q.put(("render", None))
                elif line.startswith("ERROR"):
                    q.put(("log", f"✗ {track['title']}: {line[:160]}"))
            proc.wait(); state["procs"].discard(proc)
            if state["cancel"]:
                track["status"] = "cancelled"
            elif proc.returncode == 0:
                if filepath:
                    apply_tag_overrides(s, filepath)
                    if s["verify"] and verify_audio(filepath) is False:
                        track["status"] = "failed"; state["fail"] += 1
                        q.put(("log", f"✗ verify: {filepath}")); q.put(("render", None)); return
                track["status"] = "done"; state["done"] += 1
                append_history(dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), title=track["title"],
                                    id=track["id"], file=filepath or "", source=track["source"]))
            else:
                track["status"] = "failed"; state["fail"] += 1
        except Exception as e:
            track["status"] = "failed"; state["fail"] += 1; q.put(("log", f"✗ {track['title']}: {e}"))
        q.put(("render", None)); q.put(("progress", None))

    def start_download(only_failed=False):
        if state["running"]: return
        if not find_tool("yt-dlp"): messagebox.showwarning(APP_NAME, T("no_ytdlp")); return
        pool = [t for t in state["tracks"] if t["status"] == "failed"] if only_failed else \
               ([t for t in state["tracks"] if t["selected"]] or list(state["tracks"]))
        if not pool: return
        Path(s["outdir"]).mkdir(parents=True, exist_ok=True)
        state.update(running=True, cancel=False, done=0, fail=0, total=len(pool), started=time.time())
        for t in pool: t["status"] = "waiting"
        render_tracks()
        def work():
            with ThreadPoolExecutor(max_workers=max(1, int(s["parallel"]))) as ex:
                list(ex.map(download_one, pool))
            state["running"] = False; q.put(("finished", None))
        threading.Thread(target=work, daemon=True).start()
        schedule_sync()

    def cancel_download():
        state["cancel"] = True
        for p in list(state["procs"]):
            try: p.terminate()
            except Exception: pass
        log(T("cancelled"))

    def schedule_sync():
        if state["sync_job"]: root.after_cancel(state["sync_job"]); state["sync_job"] = None
        h = int(s.get("sync_h") or 0)
        if h > 0:
            state["sync_job"] = root.after(h * 3600 * 1000, lambda: read_lists(auto_start=True))
            log(f"auto-sync: {h}h")

    def poll_queue():
        try:
            while True:
                kind, payload = q.get_nowait()
                if kind == "log": log(payload)
                elif kind == "tracks":
                    state["tracks"] = payload; render_tracks(); prog_label.configure(text=T("ready"))
                elif kind == "render": render_tracks()
                elif kind == "autostart": start_download()
                elif kind in ("progress", "finished"):
                    el = fmt_duration(time.time() - state["started"]) if state["started"] else "0:00"
                    prog_label.configure(text=T("progress", done=state["done"], total=state["total"],
                                                fail=state["fail"], elapsed=el))
                    progress.configure(maximum=max(1, state["total"]),
                                       value=state["done"] + state["fail"])
                    if kind == "finished": log(prog_label.cget("text"))
        except queue.Empty:
            pass
        root.after(300, poll_queue)

    # ---- library tab
    lib_top = ttk.Frame(tab_lib, padding=8); lib_top.pack(fill="x")
    lh = ttk.Label(lib_top, text=T("lib_hint")); lh.pack(side="left"); widgets["labels"].append((lh, "lib_hint"))
    lib_cols = ("name", "folder", "size")
    lib_tree = ttk.Treeview(tab_lib, columns=lib_cols, show="headings")
    for c, w in zip(lib_cols, (560, 320, 110)):
        lib_tree.heading(c, text=c); lib_tree.column(c, width=w)
    lib_tree.pack(fill="both", expand=True, padx=8, pady=4)
    lib_btns = ttk.Frame(tab_lib, padding=8); lib_btns.pack(fill="x")
    def scan_lib():
        state["lib"] = scan_library(s["outdir"])
        lib_tree.delete(*lib_tree.get_children())
        for i, r in enumerate(state["lib"]):
            lib_tree.insert("", "end", iid=str(i), values=(r["name"], r["folder"], f"{r['size_mb']} MB"))
        log(f"library: {len(state['lib'])}")
    button(lib_btns, "lib_scan", scan_lib).pack(side="left", padx=2)
    def export(kind):
        if not state["lib"]: scan_lib()
        dest = filedialog.asksaveasfilename(defaultextension="." + kind,
                    filetypes=[(kind.upper(), "*." + kind)])
        if dest:
            (export_m3u if kind == "m3u" else export_csv)(state["lib"], dest); log(dest)
    button(lib_btns, "lib_export_m3u", lambda: export("m3u")).pack(side="left", padx=2)
    button(lib_btns, "lib_export_csv", lambda: export("csv")).pack(side="left", padx=2)
    def play_selected():
        sel = lib_tree.selection()
        if sel: open_path(state["lib"][int(sel[0])]["path"])
    button(lib_btns, "lib_play", play_selected).pack(side="left", padx=2)
    button(lib_btns, "open_folder", lambda: open_path(s["outdir"])).pack(side="left", padx=2)

    # ---- tools tab
    tools_text = tk.Text(tab_tools, height=22, font=(ui_font(), 11), wrap="word")
    tools_text.pack(fill="both", expand=True, padx=8, pady=8)
    def show_tools():
        lines = [f"{APP_NAME} v{VERSION}", T("tagline"), ""]
        for name in ("yt-dlp", "ffmpeg", "ffprobe", "deno"):
            p = find_tool(name); lines.append(f"{name}: {p or '—'}  |  {tool_version(p)}")
        lines += ["", T("legal") + ":", T("legal_text"), "",
                  "強過截圖版之處 / Stronger than the screenshot version:",
                  "1. 多清單一次貼入＋匯入 .txt，逐首勾選／篩選／反選／去重複",
                  "2. 情境預設（手機慳位／收藏／原音／FLAC／播客）＋ 8 種格式",
                  "3. 歌詞另存或嵌入、SponsorBlock、章節分拆、響度標準化",
                  "4. 失敗一鍵重試、停止保留續傳、自動同步清單（定時抓新歌）",
                  "5. 資料庫掃描＋匯出 M3U/CSV 俾手機車機、FFprobe 逐首驗證",
                  "6. 雙模式（一般大字大掣／進階全功能）、三語、高對比、字體三級以上",
                  "7. 標籤覆寫套用到成品、檔名／資料夾三種排法、下載歷史紀錄"]
        tools_text.configure(state="normal"); tools_text.delete("1.0", "end")
        tools_text.insert("end", "\n".join(lines)); tools_text.configure(state="disabled")
    tools_btns = ttk.Frame(tab_tools, padding=8); tools_btns.pack(fill="x")
    button(tools_btns, "tools_check", show_tools).pack(side="left", padx=2)
    def update_ytdlp():
        def work():
            try:
                TOOLS_DIR.mkdir(parents=True, exist_ok=True)
                name = {"win32": "yt-dlp.exe", "darwin": "yt-dlp_macos"}.get(sys.platform, "yt-dlp_linux")
                url = f"https://github.com/yt-dlp/yt-dlp/releases/latest/download/{name}"
                dest = TOOLS_DIR / ("yt-dlp.exe" if os.name == "nt" else "yt-dlp")
                urllib.request.urlretrieve(url, dest)
                if os.name != "nt": dest.chmod(0o755)
                q.put(("log", T("update_ok")))
            except Exception as e:
                q.put(("log", T("update_fail", e=e)))
            q.put(("tools", None))
        threading.Thread(target=work, daemon=True).start()
    button(tools_btns, "tools_update", update_ytdlp).pack(side="left", padx=2)

    apply_style(); refresh_combo_labels(); set_mode(); show_tools(); render_tracks()
    log(T("ready") + ("" if find_tool("yt-dlp") else "  ⚠ " + T("no_ytdlp")))
    if sys.platform == "darwin":
        root.bind_all("<Command-q>", lambda _e: root.destroy())
        try: root.createcommand("::tk::mac::Quit", root.destroy)
        except Exception: pass
    root.after(300, poll_queue)
    root.protocol("WM_DELETE_WINDOW", lambda: (save_settings(s), root.destroy()))
    root.mainloop()

if __name__ == "__main__":
    if "--version" in sys.argv:
        print(f"{APP_NAME} v{VERSION}")
    elif "--selftest" in sys.argv:
        assert parse_urls("https://a.b/1\nhttps://a.b/1\n# x\nhttps://a.b/2") == ["https://a.b/1", "https://a.b/2"]
        assert sanitize('a/b:c*d?') == "a b c d"
        assert fmt_duration(3725) == "1:02:05"
        print("selftest OK")
    else:
        run_gui()
