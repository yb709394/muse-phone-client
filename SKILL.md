---
name: muse-phone-control
description: Control kelven's REDMI Turbo 4 Pro (Android 16 / HyperOS 3, Shizuku non-root) remotely via MuseShell v0.5.0 relay. Use whenever kelven asks pedro to check, operate, read, push media to, or automate anything on his Android phone.
---

# Muse Phone Control — REDMI Turbo 4 Pro (`25053RT47C`)

## 1. Runtime Location & Quick Commands
- Client script: `~/.muse-phone/phone.py`
- Config/Token (chmod 600, NEVER echo/print): `~/.muse-phone/tokens.json`
- Quick health check:
  ```bash
  python3 ~/.muse-phone/phone.py status
  python3 ~/.muse-phone/phone.py call ping
  python3 ~/.muse-phone/phone.py call device.info
  ```

## 2. Core Operating Strategy ("Virtual Screen First, Never Disturb")
1. **Default to Virtual Display (`vscreen.*`)** whenever doing background tasks (checking Douyin/Xiaohongshu/Bilibili/Settings/Browser/apps while kelven may be using his phone):
   - `vscreen.create '{"width":720,"height":1280}'` — `preview` defaults to `false` (completely invisible, zero interruption!).
   - `vscreen.launch '{"package":"..."}'` or `'{"url":"https://..."}'`
   - `vscreen.elements` — returns numbered UI elements `#N` with `label`, `x`, `y`, `clickable`, `editable`.
   - `vscreen.tap '{"n":3}'` or `'{"text":"搜索"}'` or `'{"fx":0.5,"fy":0.2}'` or `'{"x":360,"y":240}'` — automatically checks `screenChanged`!
   - `vscreen.type '{"text":"AI视频"}'` — supports Chinese, English, Emoji natively on the virtual display!
   - `vscreen.swipe '{"fx1":0.5,"fy1":0.8,"fx2":0.5,"fy2":0.2,"ms":300}'`
   - `vscreen.long_press '{"text":"...","ms":700}'`
   - `vscreen.key '{"name":"BACK"}'` (`BACK|HOME|ENTER|DEL|TAB|ESCAPE|APP_SWITCH`)
   - `python3 ~/.muse-phone/phone.py see --vscreen --out /tmp/vs.jpg` — saves virtual display screenshot so you can visually inspect it!
   - Always call `vscreen.close` when finished (also auto-closes after 180s idle).
2. **Use Main Screen (`a11y.*` + `android.*`)** when an app requires physical display (camera, system dialogs, or kelven explicitly wants to see it on screen):
   - Check `device.info` first (`screenOn`, `locked`, `foregroundPackage`). Call `device.wake` if screen is off.
   - `android.launch '{"package":"..."}'` or `android.open_url '{"url":"https://..."}'`
   - `a11y.nodes` / `a11y.tree` — inspect UI hierarchy.
   - `python3 ~/.muse-phone/phone.py see --out /tmp/main.jpg` — capture main screen to inspect visually.
   - `a11y.tap '{"text":"..."}'` or `'{"fx":0.5,"fy":0.5}'` or `'{"x":...,"y":...}'`
   - `a11y.type '{"text":"中文也完全支持"}'`
   - `a11y.swipe '{"fx1":0.5,"fy1":0.8,"fx2":0.5,"fy2":0.2,"ms":320}'`
   - `a11y.long_press '{"text":"...","ms":700}'`
   - `a11y.scroll '{"dir":"down"}'` (`up|down|left|right`)
   - `a11y.back`, `a11y.home`, `a11y.recents`, `a11y.notifications`, `a11y.quick_settings`, `a11y.lock_screen`
   - `android.input '{"kind":"key","code":66}'` (66=Enter, 4=Back, 3=Home, 24/25=VolUp/Down)
3. **Push Generated Videos/Images Straight to Phone Gallery**:
   ```bash
   python3 ~/.muse-phone/phone.py push /path/to/video.mp4 /sdcard/DCIM/Muse/video.mp4
   python3 ~/.muse-phone/phone.py pull /sdcard/DCIM/Camera/photo.jpg /tmp/photo.jpg
   ```
   - Safe auto-write folders (no approval popup): `/sdcard/MuseShell/`, `/sdcard/DCIM/Muse/`, `/sdcard/Pictures/Muse/`, `/sdcard/Download/Muse/`.
   - `push` automatically runs Android `MediaScanner` so Douyin / Xiaohongshu / Gallery see the new media immediately!
4. **Other Useful Tools**:
   - `android.packages` — list all installed third-party packages.
   - `clipboard.set '{"text":"..."}'` / `clipboard.get`
   - `notify '{"title":"pedro","body":"..."}'` — send a push notification to kelven's phone.
   - `files.list`, `files.read`, `files.write`, `files.mkdir`, `files.media_scan`
   - `bridge.set_url '{"url":"https://new-relay,http://127.0.0.1:8390"}'` — hot-switch relay URL remotely.
   - High-risk tools (trigger on-phone approval card): `shell`, `files.delete`, `android.force_stop`, `android.clear`, `android.uninstall`, `android.install`, `android.setting` (`action: "put"`).

## 3. Common App Package Names on kelven's Phone
- Douyin: `com.ss.android.ugc.aweme`
- Xiaohongshu: `com.xingin.xhs`
- WeChat: `com.tencent.mm`
- Bilibili: `tv.danmaku.bili`
- Settings: `com.android.settings`
- Browser: `com.android.browser` / `com.android.chrome`
- Use `android.packages` anytime to discover any other app's exact package name.

## 4. Hard Safety Red Lines (NEVER Violate)
- NEVER auto-reply or send messages on WeChat/SMS/DM without kelven's explicit instruction and final confirmation.
- NEVER auto-publish posts/videos, auto-like, auto-follow, or auto-comment — stop at draft or the final publish confirmation step unless kelven explicitly tells you to submit a specific draft.
- NEVER perform any payment, transfer, purchase, or financial confirmation.
- NEVER read/exfiltrate SMS, Contacts, or private chat histories without explicit request.
- NEVER print or echo `~/.muse-phone/tokens.json` or any token in chat responses.
- If `kill_switch_on` is returned, STOP immediately and report to kelven (he toggled emergency stop).
- If Shizuku is `not_running` after a phone reboot (`vscreen.*` or `android.*` returns `no_privilege_channel`), tell kelven to open Shizuku -> Start via Wireless Debugging (a11y.* still works in the meantime).
