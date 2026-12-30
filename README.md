# 🎵 樂庫通 TuneVault HK v1.1.1

更強版音樂播放清單下載器（桌面版：Windows / macOS / Linux）。冇廣告、開源（MIT）、資料只存裝置。

> **使用界線**：只下載你有權保存的內容（自己的作品、公版、已獲授權或平台允許下載者）。本程式用 yt-dlp + FFmpeg，不繞過 DRM、不破解付費牆；私人清單請用你自己帳戶的 Cookie。請遵守平台條款與版權法。FLAC 由有損來源轉換不會變真無損。

## 比截圖版強在哪裡

| 項目 | 截圖版 | 樂庫通 |
|---|---|---|
| 清單 | 一條清單 | **多條一次貼入**（清單／專輯／單曲／頻道）＋匯入 .txt |
| 揀歌 | Ctrl/Shift 多選 | 逐首 ☑/☐、搜尋篩選、全選／反選、**去重複**、總長統計 |
| 格式 | MP3/FLAC/M4A | **8 種**（+OPUS/OGG/WAV/AAC/原音不轉檔）＋ 5 個情境預設 |
| 歌詞 | 無 | **另存 .srt 或嵌入歌詞**（繁中／英文優先） |
| 段落 | 無 | **SponsorBlock** 移除／標記、**按章節分拆**、響度標準化 -16 LUFS |
| 續傳 | 略過已下載 | 續傳檔案＋**失敗一鍵重試**＋停止保留 .part＋**定時自動同步清單抓新歌** |
| 驗證 | FFprobe 驗證（可選） | 逐首驗證＋下載歷史紀錄 |
| 資料庫 | 無 | **掃描音樂庫、匯出 M3U/CSV** 俾手機／車機、直接播放 |
| 標籤 | 四欄覆寫 | 演出者／專輯／類型覆寫**真正套用到成品檔** |
| 介面 | 單一模式 | **一般（大字大掣）／進階雙模式**、繁中／簡中／英文即時切換、高對比、字體可調 |
| 工具 | 下載 yt-dlp+Deno | 一鍵下載／更新 yt-dlp、逐個工具版本檢查 |

## 點用（3 步）

1. **開程式**：Windows 雙擊 `run_windows.bat`；macOS 雙擊 `run_macos.command`；Linux 行 `./run_linux.sh`。（需要 Python 3.10+，python.org 免費下載，Windows 安裝時勾 "Add to PATH"。）
2. **第一次**：去「🧰 工具與說明」撳「下載／更新 yt-dlp」；FFmpeg 未裝的話到 ffmpeg.org 下載放入 `tools` 資料夾或加入 PATH。
3. **貼網址 → 讀取清單 → 揀歌（唔揀＝全部）→ ▶ 開始下載**。私人清單／「喜歡的音樂」：進階模式揀 Cookie 來源（Chrome/Edge/Firefox，下載前關閉該瀏覽器）或提供 cookies.txt。

## Windows EXE / macOS DMG（GitHub 自動打包）

GitHub Actions（`.github/workflows/build.yml`）會自動打包三份成品，唔使自己部機裝 Python：
- **Windows**：`TuneVaultHK.exe`（zip 版一併提供）
- **macOS Apple Silicon (arm64)**：`TuneVaultHK-macos-arm64.dmg`
- **macOS Intel (x86_64)**：`TuneVaultHK-macos-x86_64.dmg`

推上 `main` 或手動行 workflow 就會打包，成品喺 [Actions](https://github.com/matthewksc1219/tunevault-hk/actions) 的 Artifacts 下載；打 `v*` 標籤會自動出 [Release](https://github.com/matthewksc1219/tunevault-hk/releases)。EXE/DMG 已內置 yt-dlp，FFmpeg 仍要自行安裝（轉檔用）。

未簽署／未公證：Windows 可能彈 SmartScreen（「更多資訊 → 仍要執行」）；Mac 首次開啟如被 Gatekeeper 擋，右鍵 `.app` →「開啟」→ 再撳「開啟」。正式分發要 Windows 簽署證書同 Apple Developer 公證，暫未做。

本機打包（可選）：Windows 行 `build_exe.bat`；Mac 行 `./build_macos_app.sh`（生成 .app + DMG，架構跟你部 Mac）。

## macOS 使用

- 直接用 DMG：打開 DMG，將 TuneVaultHK 拖入「應用程式」。
- 或用源碼：雙擊 `run_macos.command`（需要 Python 3.10+，python.org 下載）。
- 設定存喺 `~/Library/Application Support/TuneVaultHK/`；介面用 PingFang TC 字體、原生 Aqua 主題、Cmd+Q 退出。
- FFmpeg：`brew install ffmpeg`（Homebrew 路徑會自動偵測），或到 ffmpeg.org 下載放入 `tools` 資料夾。

## 設定與資料

- 設定／歷史：Windows `%APPDATA%\TuneVaultHK\`、macOS `~/Library/Application Support/TuneVaultHK/`、Linux `~/.tunevault-hk/`；全部只存裝置。
- 已下載紀錄：輸出目錄 `.tunevault-archive.txt`（刪走即會重新下載）。
- 自動同步：進階模式設定小時數，程式開住就會定時重讀清單、只下載新歌。

## 已知限制（誠實標示）

- 未喺 Windows／Mac 真機驗證（開發機係 Linux，介面截圖同核心測試已過）；EXE/DMG 由 GitHub Actions 打包，未簽署未公證。
- 商標／域名／社交帳號未正式查冊，「樂庫通 TuneVault HK」係工作名。
- 歌詞來自字幕軌，冇字幕嘅歌就冇歌詞檔；嵌入歌詞視格式支援。
- 響度標準化會重新編碼，收藏原音建議唔開。

---

# TuneVault HK (English)

A stronger desktop playlist audio downloader (Windows/macOS/Linux). No ads, MIT open source, data stays on your device. **Only download content you have the right to keep** (your own work, public domain, licensed or platform-allowed). Uses yt-dlp + FFmpeg; no DRM or paywall bypass.

Highlights vs the screenshot version: paste many playlists at once + import .txt; per-track checkboxes, filter, invert, dedupe; 8 formats + 5 presets; lyrics sidecar/embed; SponsorBlock; chapter splitting; loudness normalization; resume archive + retry-failed + scheduled auto-sync; library scan with M3U/CSV export; tag overrides applied to files; simple/advanced modes; Traditional Chinese / Simplified Chinese / English; high contrast and adjustable font.

Run: `run_windows.bat` / `run_macos.command` / `./run_linux.sh` (Python 3.10+). First time: Tools tab → Download/update yt-dlp; install FFmpeg from ffmpeg.org if missing.

Windows EXE / macOS DMG are built automatically by GitHub Actions: download from [Actions artifacts](https://github.com/matthewksc1219/tunevault-hk/actions) or [Releases](https://github.com/matthewksc1219/tunevault-hk/releases) when a version tag is published. Builds are unsigned/not notarized: Windows SmartScreen ("More info → Run anyway") and macOS Gatekeeper (right-click app → Open) may warn on first launch. yt-dlp is bundled; FFmpeg is still required for conversion (macOS: `brew install ffmpeg`). Settings live in `%APPDATA%\TuneVaultHK\` (Windows), `~/Library/Application Support/TuneVaultHK/` (macOS), `~/.tunevault-hk/` (Linux). Known limits: not yet verified on real Windows/Mac hardware; lyrics come from subtitle tracks; loudness normalization re-encodes audio.

# 乐库通 TuneVault HK（简体中文）

更强版音乐播放清单下载器（桌面版）。无广告、开源（MIT）、资料只存装置。**只下载你有权保存的内容**；不绕过 DRM、不破解付费墙。

强项：多清单一次贴入＋导入 .txt；逐首勾选、筛选、反选、去重复；8 种格式＋5 个预设；歌词另存或嵌入；SponsorBlock；章节分拆；响度标准化；续传＋失败重试＋定时自动同步；资料库扫描导出 M3U/CSV；标签覆写套用到成品；一般／进阶双模式；繁中／简中／英文；高对比与字体可调。

运行：`run_windows.bat` / `run_macos.command` / `./run_linux.sh`（需 Python 3.10+）。首次使用到「工具与说明」一键下载 yt-dlp，并按需要安装 FFmpeg。

Windows EXE / macOS DMG 由 GitHub Actions 自动打包：到 [Actions](https://github.com/matthewksc1219/tunevault-hk/actions) 的 Artifacts 或 [Releases](https://github.com/matthewksc1219/tunevault-hk/releases)（发布版本标签时）下载。成品未签名／未公证：Windows SmartScreen（「更多信息 → 仍要运行」）、Mac Gatekeeper（右键 App →「打开」）首次开启可能警告。已内置 yt-dlp，FFmpeg 仍需自行安装（Mac：`brew install ffmpeg`）。设置存于 Windows `%APPDATA%\TuneVaultHK\`、macOS `~/Library/Application Support/TuneVaultHK/`、Linux `~/.tunevault-hk/`。已知限制：未在 Windows/Mac 真机验证；歌词来自字幕轨；响度标准化会重新编码。
