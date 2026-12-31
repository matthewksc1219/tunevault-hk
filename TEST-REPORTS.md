# 其他 Muse 獨立測試報告（合併中）

## Beatrice（用戶流程，2026-12-30）
- README 三步清楚；新手卡點：Python/FFmpeg 安裝、未簽署 SmartScreen/Gatekeeper、私人清單 Cookie。
- 一般模式大字大掣合理，未真機驗撳錯。
- 功能清單 README 誠實標未真機未簽署，唔誇大；實際未逐項驗。
- 三改善：EXE/DMG 內置 FFmpeg 或一鍵安裝；首次精靈自動檢查工具；一般模式只留貼網址／揀格式／開始，進階先出 Cookie／同步。

## Diana（文字三語獨立 QC，2026-12-30）
- 三語 FAIL 輕微至中等：字典對齊主要文字冇缺譯；README 簡體疑似亂碼、英文／簡體版短過繁中（缺 EXE/DMG 未簽署警告、已知限制、macOS 說明）；語言下拉顯示代碼而非語言名。
- 雙模式 FAIL 中等：預設進階字體 11；一般模式只收 adv_frame，設定列仍全顯示、字體唔自動變大，與 README 大字大掣不一致；高對比／字體可調 PASS；網址輸入框 Consolas 11 寫死唔跟設定。
- README 大致 PASS：三步清楚誠實標未驗；Python/FFmpeg 門檻高，冇 EXE/DMG 直接下載連結，建議補 Releases 同截圖。
- 真機、EXE/DMG 開啟、下載功能未驗。

## GitHub Actions 打包（2026-12-30）
- run #3 success：test、Windows EXE（68.1MB）、macOS arm64 DMG（47.9MB）、macOS x86_64 DMG（12.5MB）。
- macos-14/13 runner 標籤過時，改 macos-latest／macos-15-intel；arm64 首次排隊 15 分鐘被取消，re-run 成功。
- Christopher／Edward 測試報告未回（Edward 先處理晚新聞 QC）。
