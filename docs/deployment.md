# RDK X5 安装与运维

本指南用于从源码部署 AIX5。所有应用运行、硬件编译和 systemd 命令均在 **RDK X5** 上执行；普通开发机的测试方法见 [README](../README.md)。示例中的 `<开发板IP>` 和 `<服务用户>` 请替换为实际值。

## 1. 准备环境

参考环境为 RDK OS 3.5.0 / Ubuntu 22.04.5、ARM64、Python 3.10。系统需要已经具备 RDK 多媒体驱动、`hbm_runtime` 与相匹配的 BPU 模型。

```bash
sudo apt-get update
sudo apt-get install -y \
  build-essential python3-dev python3-venv pkg-config curl \
  ffmpeg libavformat-dev libavcodec-dev libavutil-dev libswscale-dev
```

RDK 的 `hb_media_codec.h`、`hb_media_error.h`、`libmultimedia`、`hbm_runtime` 来自 RDK OS/SDK，不是上述通用 Ubuntu 软件包提供的。不要用普通 x86 的库或模型替换板端组件。

将仓库放在服务用户可访问的目录，例如 `/opt/aix5-ai` 或自己的主目录。安装脚本不支持路径中的空格和非 ASCII 字符；后续命令在项目根目录执行。

## 2. 编译原生媒体程序

默认硬件解码路径：

```bash
gcc -O2 -std=c11 -I/usr/include -L/usr/hobot/lib \
  -Wl,-rpath,/usr/hobot/lib \
  -o native/rdk_capture_mm native/rdk_capture_mm.c \
  -lmultimedia -lavformat -lavcodec -lavutil -lpthread
```

硬件 H.264 编码库与共享编码进程：

```bash
gcc -O2 -shared -fPIC -I/usr/include -L/usr/hobot/lib \
  -Wl,-rpath,/usr/hobot/lib \
  -o native/librdk_h264_encoder.so native/rdk_h264_encoder.c \
  -lmultimedia

gcc -O2 -DAIX5_STREAM_MAIN -I/usr/include -L/usr/hobot/lib \
  -Wl,-rpath,/usr/hobot/lib \
  -o native/rdk_video_stream native/rdk_h264_encoder.c \
  -lmultimedia -lswscale -lavutil -lpthread
```

部分摄像机的 `/stream/main` 兼容路径会使用 legacy 采集器。系统安装了 `sp_codec.h` 与 `libspcdev` 时，也应编译：

```bash
gcc -O2 -std=c11 -I/usr/include -I/usr/include/spcdev -L/usr/hobot/lib \
  -Wl,-rpath,/usr/hobot/lib \
  -o native/rdk_capture native/rdk_capture.c \
  -lspcdev -lavformat -lavcodec -lavutil -lpthread
```

头文件和动态库路径以实际 RDK SDK 为准；若 legacy SDK 不在示例路径，按系统安装位置调整 `-I` / `-L`。生成的可执行文件、共享库和模型均由 `.gitignore` 排除。

## 3. Python 环境、模型与 RTSP 服务

```bash
python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install -e .
bash deploy/install-mediamtx.sh
```

`--system-site-packages` 用于访问 RDK OS 中的硬件 Python 运行时。MediaMTX 安装脚本下载固定的 **v1.21.2 Linux ARM64** 包并验证 SHA-256，安装到 `native/mediamtx`；应用负责管理它，不需要另建 MediaMTX 服务。

当前模型路径：

| 模型 | 默认位置 |
|---|---|
| mono2d body | `/opt/tros/humble/lib/mono2d_body_detection/config/multitask_body_head_face_hand_kps_960x544.hbm` |

事件图片的简短标题由开发板上的 InternVL3 1B 异步生成。默认模型目录为服务用户的
`~/aix5-ai/vision_models/internvl3-1b/run`，其中应包含
`vit_model_int16_VL3_1B_Instruct_X5.bin` 和
`qwen2_5_q8_0_InternVL3_1B_Instruct.gguf`。事件截图会先保存并显示规则标题，VLM
完成后回写 `ai_title`。事件页和图片弹窗会自动更新标题，CSV 导出包含该字段。
任务以 `pending` / `processing` 状态保存在 SQLite，重启后继续；单次失败最多重试一次，
最终失败保留规则标题并显示“画面描述暂不可用”。旧历史事件不会自动补跑。

使用官方 `tros-humble-hobot-llamacpp` 的本地图片模式，图像模型使用 BPU，语言模型使用 CPU。
一个后台任务串行执行，默认限制语言模型为 4 个线程并降低 CPU 调度优先级，输出完成即退出释放模型资源。
人体检测循环不等待标题生成，但两者仍共享开发板 CPU、BPU 和内存；上线时应验证并行运行的延迟。
描述仅依据画面，不将规则条件或模型类别文字拼入提示词，生成内容仍可能有误，不能取代原有事件规则。

X5 需先用 `sudo srpi-config` 的 ION 配置选择 `320MB+640MB+640MB`（官方称为 1.6GB），
重启后核对实际生效值。缺少模型或运行时时自动停用标题生成。
在“系统设置 → 大模型设置”中修改启用开关、最小检测间隔和提示词，保存后立即应用并持久化。
间隔默认 60 秒，范围 0–86400 秒，按全设备两次任务的开始时间计算（重试也遵守）；
0 表示仅串行处理、不额外等待，期间新事件照常保存并排队。上次开始时间持久化，重启不会重置间隔。
关闭时停止当前任务并暂停队列，重新开启后继续；关闭期间的新事件不进入大模型队列。
提示词最多 4096 字，从下一次识别生效，所有事件统一使用此提示词，目标缺失事件不再使用隐藏的专用提示词。
认证后的 `GET/PATCH /api/large-model` 提供配置读写，设置备份中包含 `settings.large_model`。

环境变量 `AIX5_EVENT_VLM_ENABLED=0` 可在运维层强制关闭，界面会显示环境限制。
`AIX5_INTERNVL3_DIR`、`AIX5_INTERNVL3_RUN_DIR`、`AIX5_INTERNVL3_TIMEOUT`（默认 90 秒）、
`AIX5_INTERNVL3_THREADS`（默认 4）分别覆盖模型目录、运行目录、超时和线程数。提示词以设备保存的设置为准。
`/api/system/status` 的 `system.event_description` 提供启用状态、当前任务、耗时及最近错误。

当前室内安防使用 TROS `mono2d_body_detection`。官方节点输出人体、人头、人脸、人手框、17 点人体关键点和 MOT 跟踪 ID；AIX5 通过本地桥接把结果转换为预览、规则和事件截图使用的统一检测结构。开发板需要安装 `/opt/tros/humble`、`mono2d_body_detection` 节点和对应 HBM 模型。仓库不包含模型权重或 RDK SDK。

使用普通登录用户运行服务时，必须执行 `sudo loginctl enable-linger <服务用户>`。
安装脚本会自动设置。logind 默认 `RemoveIPC=yes`，最后一个 SSH 会话退出时可能清理该用户的
POSIX 共享内存，使 FastDDS 结果传输中断，表现为视频继续播放但检测框消失。
启用 linger 保留该服务用户的运行环境，无需修改全局 IPC 清理策略。部署验证须包含退出全部 SSH
会话后从 HTTP 接口连续观察推理计数，并检查 `loginctl show-user <服务用户> -p Linger` 为 `yes`。

人体桥接同时监测检测进程、结果连接和结果流；无结果持续到推理超时时自动重建唯一的共享检测进程。
单帧超过 2 秒未返回时改用该通道最新帧重试，使用新帧标识隔离迟到结果；总等待仍受 10 秒保护。
单路偶发丢帧而其他通道仍有结果时不会触发全局重启。`/api/system/status` 的 `system.body_detection`
包含子进程 PID、结果数、结果间隔和恢复次数。诊断日志为数据目录 `body-runtime.log`，最大 2 MB，保留两份轮转备份。

预览画面会分别渲染四类人体相关框；人体框叠加 17 点关键点骨架和跟踪 ID。事件 JPEG 保持干净，事件页面根据事件元数据在图片外部渲染当前规则目标类别对应的框，规则与 AI 显示均不再暴露 COCO 其他类别。

## 4. 首次运行

```bash
export AIX5_DATA_DIR="$PWD/data"
export AIX5_BASE_URL="http://<开发板IP>:8080"
aix5-ai
```

另一个终端读取初始账号：

```bash
cat ./data/initial-admin.txt
```

在浏览器访问 `http://<开发板IP>:8080`。用户名为 `admin`，密码为文件中的随机值。登录后可在系统设置修改用户名和密码；已有安装升级时不会重置账号。

`AIX5_BASE_URL` 必须是其他设备可访问的地址，才能将网关媒体和事件提供给 HA。未设置时默认 `http://127.0.0.1:8080`，适合本机启动检查。环境变量只影响新数据目录的默认设置；已有数据目录使用数据库中保存的地址。

### 已有安装更换 IP

地址变更通过已登录会话更新设置 API，不需要重建数据库。以下示例在开发板本机运行，密码交互输入，Cookie 只在进程内存中保存：

```bash
venv/bin/python -c '
import getpass
import httpx

base = input("当前 Web 地址，例如 http://127.0.0.1:8080：").strip()
username = input("AIX5 用户名：").strip()
password = getpass.getpass("AIX5 密码：")
new_base = input("新的局域网地址，例如 http://<开发板IP>:8080：").strip()
with httpx.Client(base_url=base, timeout=15) as client:
    client.post("/api/auth/login", json={"username": username, "password": password}).raise_for_status()
    try:
        client.patch("/api/settings", json={"base_url": new_base}).raise_for_status()
        print("地址已更新")
    finally:
        client.post("/api/auth/logout")
'
```

如果先用 `./data` 试运行，再安装 systemd，请为服务指定同一数据目录，或在停机状态下迁移数据。使用空的新目录会生成新的账号与设备身份。

## 5. systemd 开机自启

安装脚本会检查代码、虚拟环境和必需的原生文件，然后渲染服务模板。它不会编译、安装 Python 依赖或下载模型。

```bash
# 仅查看生成的服务配置，不写文件、不操作 systemd
AIX5_BASE_URL="http://<开发板IP>:8080" bash deploy/install.sh --dry-run

# 使用当前非 root 用户作为服务用户
sudo env \
  AIX5_SERVICE_USER="$USER" \
  AIX5_BASE_URL="http://<开发板IP>:8080" \
  bash deploy/install.sh
```

脚本默认将数据写到 `/var/lib/aix5-ai`。若要沿用上一步的试运行数据，将两条命令都加上 `AIX5_DATA_DIR="$PWD/data"`。

| 安装参数 | 默认值 |
|---|---|
| `AIX5_SERVICE_USER` | `SUDO_USER`，否则当前非 root 用户；账号须已存在并有硬件访问权限 |
| `AIX5_APP_DIR` | 安装脚本所在仓库 |
| `AIX5_VENV_DIR` | `<应用目录>/venv` |
| `AIX5_DATA_DIR` | `/var/lib/aix5-ai` |
| `AIX5_PORT` | `8080` |
| `AIX5_BASE_URL` | `http://127.0.0.1:<端口>`；部署时设为可达的局域网地址 |

`deploy/aix5-ai.service` 是占位符模板，应由脚本渲染后安装。不要直接把未渲染模板复制给 systemd。安装器只设置数据目录自身的权限和属主，不递归改写已有文件所有权。

```bash
systemctl status aix5-ai
journalctl -u aix5-ai -f
sudo systemctl restart aix5-ai
```

升级代码或重新安装服务模板后，执行 `sudo systemctl restart aix5-ai` 让新版本生效。运行实例仍使用原持久数据。

## 网络与应用配置

| 端口 / 协议 | 用途 |
|---|---|
| `8080/TCP` | Web、设置 API、ONVIF SOAP |
| `8554/TCP` | MediaMTX RTSP 输出 |
| `3702/UDP` | ONVIF WS-Discovery 发现 |
| WebRTC 协商的 UDP 端口 | 浏览器实时音视频，要求局域网可达 |

ONVIF 服务路径包括 `device_service`、`media_service`、`analytics_service`、`events_service`，统一位于 `/onvif/` 下。HA 添加时填写 HTTP 端口，不填 RTSP 端口。

| 应用环境变量 | 默认值 / 作用 |
|---|---|
| `AIX5_DATA_DIR` | `./data`；应用直接运行时的数据目录 |
| `AIX5_HOST` | `0.0.0.0`；CLI 监听地址 |
| `AIX5_PORT` | `8080`；CLI 端口及初始 URL 端口 |
| `AIX5_BASE_URL` | `http://127.0.0.1:<端口>`；首次初始化地址 |
| `AIX5_CAPTURE_BIN` | `native/rdk_capture_mm` |
| `AIX5_LEGACY_CAPTURE_BIN` | `native/rdk_capture` |
| `AIX5_ENCODER_LIB` | `native/librdk_h264_encoder.so` |
| `AIX5_MEDIAMTX_BIN` | `native/mediamtx` |
| `AIX5_MODEL_PATH` | 默认 YOLO11n 模型路径 |

系统设置中的“当前网络地址”会列出运行网卡上的 IPv4 和 IPv6 地址。远程访问设置按 ddns-go 的 provider 目录展示阿里云、腾讯云、华为云、百度云、Cloudflare、DNSPod、GoDaddy、Vercel、CloudNS、deSEC 等服务商；当前实际接入 Cloudflare API Token、DNSPod `Token ID,Token`、阿里云 `AccessKey ID,AccessKey Secret`、腾讯云 `SecretId,SecretKey`、百度云 Access Key/Secret Key 和华为云 Access Key/Secret Key。Access Key ID 和 Secret 分开填写，IPv4/IPv6 分别选择上报地址。DDNS 固定每 5 分钟检查一次，每种记录只在地址不同于上次成功上报值时提交 DNS 写入；地址未变化时不调用 provider 的写入接口。凭据加密保存在数据目录 `.onvif-secret.key` 对应的 Fernet 密文中；备份和恢复时必须同时保留数据库与该密钥。启用 DDNS 后，应用启动时和按设置的周期执行更新，页面也提供手动更新入口。更新需要开发板能够访问 DNS 服务商 API，公网 IPv4 / IPv6 不可用时会在页面状态中报告失败原因。

安装器生成的 unit 显式设置自身支持的路径和地址变量；其他模型或运行时变量需要写入 systemd override 才会传给服务。例如：

```bash
sudo systemctl edit aix5-ai
```

填写：

```ini
[Service]
Environment=AIX5_MODEL_PATH=/path/to/compatible-yolo11n.bin
```

然后重启服务。

## 备份与恢复

为了得到一致的数据库和截图集合，先停止应用，再复制整个数据目录：

```bash
sudo systemctl stop aix5-ai
sudo tar -czf /path/to/private-backup/aix5-data.tgz -C /var/lib/aix5-ai .
sudo systemctl start aix5-ai
```

若使用自定义数据目录，请替换命令中的路径，并提前创建备份目录。备份包含摄像机配置和账号信息，应放在私有位置，不能加入 Git 仓库。

恢复时保持数据库、事件目录与 `.onvif-secret.key` 配套，并确认服务用户可以访问。仅恢复数据库但丢失密钥时，严格 ONVIF Digest 不会接受未验证的摘要；成功网页登录可重新初始化当前凭据。`mediamtx.json` 是运行时生成文件，应用会按保存的账号重新生成。

## 验证与排错

```bash
# 普通开发机或板端：回归测试
python -m pip install -e '.[dev]'
python -m pytest -q

# 板端：纯合成输入，不读取摄像机图像
python tools/verify_native_stream.py
python tools/verify_native_backpressure.py
python tools/verify_native_backpressure.py --shutdown-while-blocked
```

其他可复用工具：

- `tools/verify_onvif_rule_events.py`：独立临时 ONVIF + RuleEngine 网关；先阅读脚本帮助，使用临时测试账号，不操作生产数据库。
- `tools/verify_ha_rule_sync.py`：在 HA 的 Python 环境中验证注册表兼容性，说明见 [HA 组件文档](../home_assistant/README.md)。

常见问题：

| 现象 | 排查方向 |
|---|---|
| 找不到 `hbm_runtime` | 核对 RDK OS 镜像、虚拟环境的 `--system-site-packages` 和模型安装 |
| 硬件编解码不可用 | 查看日志中的 native 阶段和错误码，核对输入 Profile、SDK 与驱动；系统设置可显式选择软件回退 |
| HA 能添加设备但不能播放 | 核对保存的 `base_url`、`8554/TCP` 可达性和 MediaMTX 状态 |
| HA 传感器仍叫 Field Detection | 安装并关联 Edge AI ONVIF Rule Sync，详见 HA 组件说明 |
| 升级后 ONVIF 认证失败 | 先用有效应用账号登录网页，检查两端时钟和数据库/密钥配对 |
| 多路预览掉帧 | 同时检查输入 FPS、编码 FPS、网页接收帧率和 CPU；降低输入负载或观看连接数 |
