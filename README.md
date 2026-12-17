# muse-phone-client

Auditable, zero-dependency Python 3 client and skill documentation for driving an Android phone running **MuseShell v0.5.x** (forked/extended from MIT-licensed [catbreast/muse-android-shell](https://github.com/catbreast/muse-android-shell) with Shizuku non-root virtual-display enhancements).

## What is in this repository (100% plain text, zero secrets)
- `phone.py` — Pure Python 3 standard-library CLI (`urllib.request` only, zero third-party packages, zero obfuscation) supporting `status`, `call`, `see` (saves screenshots to file), `push` (chunked binary upload to phone storage + MediaScanner), and `pull` (chunked binary download).
- `SKILL.md` — `muse-phone-control` skill reference covering all MuseShell v0.5.x tools (`a11y.*`, `vscreen.*`, `device.*`, `files.*`, `clipboard.*`, `android.*`, `notify`) and hard safety boundaries.
- `CONNECT_GUIDE.md` — REST protocol specification (`GET /status`, `POST /call`, `POST /wait`) and 6-item end-to-end acceptance checklist.
- `LICENSE` — MIT License.

## Security Model
- **Zero credentials in this repository**: Relay URL and `admin` token are supplied privately by the device owner and stored locally at `~/.muse-phone/tokens.json` (`chmod 600`).
- **Dual-token separation**: The phone uses a separate `phone` token (`/poll`, `/result`); the cloud agent uses only the `admin` token (`/status`, `/call`, `/wait`).
- **On-device guardrails**: Sensitive operations (`shell`, `files.delete`, `android.uninstall`, `android.clear`, `android.setting put`) require interactive confirmation on the phone; a floating Kill Switch (`M`) freezes all tools except `ping`/`status` instantly.

## Quick Setup (after auditing `phone.py` and `SKILL.md`)
```bash
mkdir -p ~/.muse-phone && chmod 700 ~/.muse-phone
cp phone.py ~/.muse-phone/phone.py && chmod 700 ~/.muse-phone/phone.py
# Write owner-supplied JSON {"base_url": "https://YOUR-RELAY-HOST", "admin": "<ADMIN_TOKEN>"}
# to ~/.muse-phone/tokens.json and lock permissions:
chmod 600 ~/.muse-phone/tokens.json

python3 ~/.muse-phone/phone.py status
python3 ~/.muse-phone/phone.py call ping
python3 ~/.muse-phone/phone.py call device.info
```
