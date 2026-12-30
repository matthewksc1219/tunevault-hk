#!/bin/bash
# 喺 Mac 上行：打包 .app + DMG（Apple Silicon 同 Intel 各自喺自己架構打包）
set -e
cd "$(dirname "$0")"
echo "架構：$(uname -m)（arm64=Apple Silicon，x86_64=Intel）"
python3 -m pip install --upgrade pyinstaller pillow
[ -f icon-512.png ] || python3 make_icon.py
# 由 icon-512.png 生成 .icns
rm -rf TuneVault.iconset && mkdir TuneVault.iconset
python3 - <<'PY'
from PIL import Image
im = Image.open("icon-512.png")
for size in (16,32,64,128,256,512):
    im.resize((size,size)).save(f"TuneVault.iconset/icon_{size}x{size}.png")
    im.resize((size*2,size*2)).save(f"TuneVault.iconset/icon_{size}x{size}@2x.png")
PY
iconutil -c icns TuneVault.iconset -o TuneVault.icns
python3 -m PyInstaller --windowed --name "TuneVaultHK" --icon TuneVault.icns \
  --osx-bundle-identifier hk.tunevault.app app.py
# 未簽署：ad-hoc 簽名，減少 Gatekeeper 阻擋（正式分發要 Apple Developer 公證）
codesign --force --deep --sign - "dist/TuneVaultHK.app" || true
hdiutil create -volname "TuneVault HK" -srcfolder "dist/TuneVaultHK.app" \
  -ov -format UDZO "dist/TuneVaultHK-$(uname -m).dmg"
echo "完成：dist/TuneVaultHK.app 同 dist/TuneVaultHK-$(uname -m).dmg"
echo "首次開啟如被 Gatekeeper 擋：右鍵 .app → 開啟 → 再撳開啟。"
