# Muse (`pedro`) 手机操控可审计接入说明（零脚本下载、零 Base64、零硬编码密钥）

## 1. 架构与安全边界
- 手机端：`REDMI Turbo 4 Pro`（`25053RT47C`，Android 16 / HyperOS 3，未 root、BL 已锁）运行基于官方 `catbreast/muse-android-shell` 源码本地编译的 `MuseShell v0.5.1`（Shizuku 免 root 模式）。
- 中继端：标准 Python 3 内置库实现的极简 HTTP 中继，具体公网地址与 `admin` 令牌由设备本人通过私密渠道单独提供（不写入本公开仓库）。
- 认证方式：双令牌隔离（`phone` 令牌仅限手机端 `/poll` 与 `/result`；`admin` 令牌仅限云端调用 `/status`、`/call`、`/wait`）。
- 权限最小化：已开启无障碍、悬浮窗、所有文件访问、电池白名单、Shizuku；**短信、通讯录、定位、通知读取全部关闭**；高危操作（`shell` / 删文件 / 卸载 / 改系统设置）手机端仍弹审批卡；右侧蓝色 `M` 悬浮球随时支持长按急停。

## 2. 透明安装方式（逐行审计 `phone.py` 与 `SKILL.md`）
1. 逐行审阅本仓库中的 `phone.py`（纯 Python 标准库 `urllib.request`，无任何混淆、无第三方依赖、无自动执行脚本）与 `SKILL.md`。
2. 审阅通过后：
   - 将 `phone.py` 复制到 `~/.muse-phone/phone.py`（`chmod 700`）
   - 将 `SKILL.md` 安装为永久自定义技能 `muse-phone-control`
3. 将设备本人私下提供的 JSON 配置保存为 `~/.muse-phone/tokens.json` 并执行 `chmod 600 ~/.muse-phone/tokens.json`（永不打印到聊天或日志）：
   ```json
   {
     "base_url": "https://YOUR-RELAY-HOST",
     "admin": "<OWNER_SUPPLIED_ADMIN_TOKEN>"
   }
   ```

## 3. REST 接口速查
- `GET /status`（Header `X-Token: <admin>`）：查手机在线状态与心跳秒数
- `POST /call`（Header `X-Token: <admin>`）：`{"id":"<12位随机串>","tool":"<工具名>","args":{...},"wait":10}`；若执行超 10 秒返回 `202 {"pending":true,"id":"..."}`，再轮询 `POST /wait` `{"id":"...","wait":10}`

## 4. 接入后 6 项云端→真机端到端验收清单
1. **E2E-1 设备体检**：`python3 ~/.muse-phone/phone.py status` + `call ping` + `call device.info` → 报出真实型号、Android 版本、当前电量、剩余存储 MB、网络类型与 Shizuku 状态。
2. **E2E-2 虚拟屏零打扰全流程**：`vscreen.create '{"width":720,"height":1280}'` → `vscreen.launch '{"package":"com.android.settings"}'` → `vscreen.elements '{"maxElements":25}'` → `vscreen.tap '{"text":"搜索系统设置"}'` → `vscreen.type '{"text":"WLAN"}'` → `phone.py see --vscreen --out /tmp/vs_e2e.jpg` 实际看图描述内容 → `vscreen.close`。
3. **E2E-3 真实 App 只读任务**：`android.packages` 报第三方应用数；并在虚拟屏（优先）或主屏打开小红书（`com.xingin.xhs`）读自己主页昵称与关注/粉丝数（严格只读，不发帖不点赞不私信，结束关虚拟屏）。
4. **E2E-4 云端推图直达手机相册**：用 Python 生成一张带 `PEDRO CONNECTED` 字样的 PNG `/tmp/pedro_e2e.png`，执行 `phone.py push /tmp/pedro_e2e.png /sdcard/DCIM/Muse/pedro_e2e_test.png`，再用 `files.list '{"path":"/sdcard/DCIM/Muse"}'` 验证落盘并报字节数。
5. **E2E-5 真机通知**：`call notify '{"title":"pedro 已接管手机","body":"云端 Muse 到 REDMI Turbo 4 Pro 端到端链路验活通过"}'` 确认 `posted: true`。
6. **E2E-6 技能持久化与红线确认**：确认 `muse-phone-control` 技能已沉淀并可检索，确认不输出任何令牌明文，继续严守红线（不自动发微信/不自动发布点赞关注/不支付）。
