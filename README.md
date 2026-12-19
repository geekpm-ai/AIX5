# AIX5 · Edge AI Vision

基于 **D-Robotics RDK X5** 的局域网 AI 视频分析应用。接入网络摄像机，在本地完成硬件解码、目标检测、区域规则判断和事件截图，并通过 ONVIF 将视频与告警接入 Home Assistant。

## 快速上手

已完成安装后，在同一局域网访问 `http://<开发板IP>:8080`。首次部署请先阅读 [安装与运维指南](docs/deployment.md)。

| 项目 | 默认值 / 使用方式 |
|---|---|
| Web / ONVIF HTTP 端口 | `8080` |
| ONVIF 设备名称 | `Edge-AI-IPC` |
| ONVIF 服务 | `http://<开发板IP>:8080/onvif/device_service` |
| RTSP 输出 | `8554/TCP`，各路地址由 ONVIF 自动提供 |
| 新安装用户名 | `admin` |
| 新安装密码 | 首次启动随机生成，查看数据目录中的 `initial-admin.txt` |
| 显示时区 | 东八区，`Asia/Shanghai` |
| 视频软件回退 | 默认关闭；在系统设置中显式开启 |

本地运行默认数据目录为 `./data`：

```bash
cat ./data/initial-admin.txt
```

使用本文 systemd 安装方式时，默认数据目录为 `/var/lib/aix5-ai`：

```bash
sudo cat /var/lib/aix5-ai/initial-admin.txt
```

已有安装升级会保留原账号，不会重置密码。Web / ONVIF 使用应用账号；SSH 使用你为开发板设置的系统账号。

设备更换局域网 IP 后，服务会在启动、ONVIF 请求和系统状态请求中按当前活动网卡地址更新保存的 `base_url`。ONVIF 的 XAddr、Snapshot、PullPoint、RTSP URI、事件截图 URL 和联动页面显示地址都会使用新的公开地址，不需要手工改代码或重新添加摄像机。

1. **添加摄像机**：在“设备管理”中扫描 ONVIF 设备，或填写 RTSP 地址；拖动设备前的手柄可调整预览顺序。
2. **选择检测类别**：打开设备的“AI 显示”，选择需要检测的目标，支持分组全选和全局全选。
3. **建立规则**：在“规则配置”点击“新增条目”，选择摄像机、触发事件、目标和阈值；区域规则可直接在画面上绘制矩形或多边形。
4. **查看事件**：事件截图保存干净原图，目标框由事件页面单独叠加显示。按系统时区选择日期与时间范围，或在右侧时间轴点击、拖选时段定位到对应事件；支持分页查看和按当前条件完整导出，可选择保留 3、7 或 30 天。
5. **接入 Home Assistant**：添加 ONVIF 集成，填写开发板 IP、端口 `8080` 和应用账号。需要规则名称与删除同步时，安装 [Edge AI ONVIF Rule Sync](home_assistant/README.md)。

## 画面预览

支持多路画面、中文检测框、输入音量和每路独立静音控制。AI 分析默认上限为每路 5 FPS，视频播放按摄像机实际输入帧率独立运行。

![多路摄像机预览、目标检测框与音频状态](img/main.png)

## 功能

| 能力 | 说明 |
|---|---|
| 摄像机接入 | ONVIF WS-Discovery 扫描、账号验证、Profile 选择，或直接添加 RTSP；支持 H.264 / H.265 输入 |
| 硬件处理 | RDK VPU 视频解码与 H.264 编码，BPU/TROS 运行 mono2d_body_detection；硬件初始化支持重试 |
| 检测类别 | 室内人体模型，默认显示人体、人头、人脸、人手和 17 点人体关键点；支持 MOT 跟踪 ID |
| 网页预览 | 卡片显示当前 H.264 / H.265 格式和分辨率；WebRTC + Opus，1920×1080 / 960×540 可选，全屏使用源尺寸；同路同模式共享编码；观看端接收不及时时自动降低编码码率以保持流畅 |
| 音频 | 探测源音频编码、解码并显示输入等级；各路独立开关，默认静音；同路网页观看共享 Opus 编码 |
| 规则 | 整幅画面或区域检测人体相关目标（人体、人头、人脸、人手）、连续命中、冷却和清除时间；新规则置顶 |
| 目标缺失规则 | 可设置目标持续缺失 1 分钟、5 分钟、10 分钟、30 分钟或 1 小时后触发一次告警；目标重新出现后复位 |
| 本地事件 | 事件 JPEG 保存干净原图，页面只在外部 Canvas 中绘制符合该事件类别、规则阈值与区域的目标框；点击图片在当前页浮层查看大图；日期时间筛选、当天时间轴、分页和完整 CSV 导出；3 / 7 / 30 天保留、容量覆盖；不录像 |
| 文件管理 | 系统设置显示数据目录、事件截图占用和可清理垃圾文件；清理不会触碰当前事件、账号或数据库 |
| 系统设置 | 预览分辨率、软件回退、事件保留、时区、当前 IPv4 / IPv6 地址、DDNS 远程访问和单用户账号修改 |
| Home Assistant | 一台 ONVIF 网关提供多路视频和规则传感器 |

事件页面按实际触发的目标类别分别叠加目标框：例如“人体进入区域”只显示区域内达到规则条件的人体；同帧中的人头、人脸、人手、区域外目标和不相关目标不会显示。同一规则包含多个目标类别时，各类别事件也分别保存对应的框元数据；目标缺失事件不显示检测框。事件 JPEG 本身保持干净，适合交给 VLM 生成描述。

当前人体模型在预览中绘制人体、人头、人脸和人手框；人体框同时绘制 17 点关键点，并在标签中显示 MOT 跟踪 ID。AI 显示和规则编辑只提供这四类人体相关目标，不再提供 COCO 车辆、宠物等类别。

事件卡片完整显示截图，点击图片会在当前页面的浮层中查看大图，也支持键盘访问。浮层可通过关闭按钮、点击遮罩或 Esc 关闭，关闭后回到原卡片。图片下方展示时间、事件类型、设备、目标和规则名称；有实际检测结果时显示置信度，不再重复展示“查看原图”或“已记录”一行。页面只提供一个“导出”入口，按当前筛选条件下载全部匹配事件的 CSV 文件。

系统设置中的“当前网络地址”按网卡列出 IPv4 和 IPv6 地址，并标记局域网、链路本地和全局地址。远程访问服务商目录参照 ddns-go 的完整 provider 清单展示，包括阿里云、腾讯云、华为云、百度云、Cloudflare、DNSPod、GoDaddy、Vercel、CloudNS、deSEC 等。当前版本已接入 Cloudflare、DNSPod、阿里云 DNS、腾讯云 DNS、百度云 DNS和华为云 DNS 的实际更新 API，其余 provider 不会出现在下拉框中。Access Key ID 和 Access Key Secret 分开保存，IPv4/IPv6 分别选择上报地址。DDNS 每 5 分钟检查一次；每种记录只在当前地址与上一次成功上报地址不同时提交 DNS 更新，地址未变化时不会调用 DNS 服务商写入接口。凭据使用数据目录中的 Fernet 密钥加密保存，不会通过设置接口返回。IPv6 链路本地地址只用于本地诊断，不会作为公网 DDNS 地址提交。

### 规则配置

每条规则对应一个传感器。同一规则的多个目标合并状态，只有正式触发规则后才上报告警，最后一个有效目标清除后复位。规则名称可以修改，传感器实体 ID 保持稳定。

新规则的默认阈值来自当前算法配置，现有 YOLO11n / YOLO11m 为 **0.35**；已有规则继续保留自己的阈值。检测算法已过滤的低分目标无法在规则层恢复，因此新设置的规则阈值不得低于算法下限。

![规则弹窗：选择摄像机、触发事件、检测目标和阈值](img/rule.png)

### ONVIF 设备添加

扫描、验证账号、读取视频 Profile 和保存连接分别显示进度。等待过程中可以取消。

<p align="center">
  <img src="img/onvif.png" alt="ONVIF 摄像机扫描与添加进度" width="560">
</p>

## 硬件与运行环境

| 项目 | 参考配置 / 要求 |
|---|---|
| 开发板 | D-Robotics **RDK X5** |
| CPU 架构 | ARM64 / aarch64，8 核 Cortex-A55 |
| 内存 | 参考开发板为 **8 GB** |
| 存储 | 参考开发板为 **32 GB TF 卡**；事件截图占用受保留天数和容量上限控制 |
| 操作系统 | **RDK OS 3.5.0 / Ubuntu 22.04.5** |
| Python | **3.10+** |
| 硬件运行时 | RDK OS 提供的 `hbm_runtime`、`hb_media_codec`，部分码流兼容路径使用 `libspcdev` |
| 模型 | 面向 RDK X5 编译的 YOLO11n / YOLO11m `.bin` 模型，不随仓库分发 |
| 摄像机 | 局域网 RTSP 或 ONVIF 摄像机；分辨率、帧率和编码 Profile 必须在板端解码能力范围内 |
| 其他依赖 | FFmpeg / FFprobe、MediaMTX Linux ARM64；浏览器支持 WebRTC |

以上是参考环境，不代表所有硬件组合的性能保证。完整 BPU / VPU 功能需要在 RDK X5 上运行；普通开发机可运行控制面和自动化测试。

### 项目外壳与打印文件

下面两张图对应项目配套的 RDK X5 外壳：第一张是外壳与开发板的三维结构视图，第二张是打印完成后的实物照片。

<p align="center">
  <img src="img/devboard-3d.png" alt="项目设计的 RDK X5 外壳三维结构视图" width="620">
</p>

<p align="center">
  <img src="img/devboard.jpeg" alt="项目设计外壳打印后的 RDK X5 实物照片" width="620">
</p>

仓库同时提供两种外壳文件：

- [RDK-BOX.step](3D/RDK-BOX.step)：STEP CAD 交换格式，适合在 CAD 软件中查看、修改和继续设计。
- [RDK-BOX.3mf](3D/RDK-BOX.3mf)：3MF 模型文件，适合导入切片软件准备打印。

外壳按当前 RDK X5 开发板和接口布局设计。打印或修改前请根据手上的板卡版本、接口位置、散热件和安装方式核对尺寸；这些模型是硬件配套资料，不属于 AIX5 运行时依赖。

官方资料：[RDK X5 文档](https://developer.d-robotics.cc/rdk_x_doc/RDK?v=3.5.0&p=RDK+X5) · [RDK 摄像机显示示例](https://developer.d-robotics.cc/rdk_x_doc/Basic_Application/pydev_demo_sample/RDK_X5/web_display_camera_sample?v=3.5.0&p=RDK+X5)

## 安装

在 RDK X5 上准备系统 SDK 与模型，进入项目目录后：

```bash
# 让虚拟环境访问 RDK OS 自带的硬件 Python 运行时
python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install -e .

# 安装固定版本的 ARM64 RTSP 服务，脚本校验 SHA-256
bash deploy/install-mediamtx.sh
```

然后按 [安装与运维指南](docs/deployment.md) 编译原生采集器、编码器，并设置开发板的局域网地址：

```bash
export AIX5_DATA_DIR="$PWD/data"
export AIX5_BASE_URL="http://<开发板IP>:8080"
aix5-ai
```

将 `<开发板IP>` 替换为真实 IP。`AIX5_BASE_URL` 用于首次初始化媒体和事件地址，已有安装使用数据库中保存的 `base_url`；地址变更方式见部署指南。

默认 Web 监听 `0.0.0.0:8080`。开机自启使用可配置的 [systemd 安装脚本](deploy/install.sh)，安装前可运行 `--dry-run` 查看生成的服务配置。

## Home Assistant

在 Home Assistant 中添加 **ONVIF**，填写：

| 字段 | 值 |
|---|---|
| 主机 | 开发板局域网 IP |
| 端口 | `8080`，ONVIF HTTP 服务端口 |
| 用户名和密码 | AIX5“系统设置 → 登录账号”中的账号 |
| 设备 | `Edge-AI-IPC` |

RTSP 端口 `8554` 由网关自动提供，不填入 ONVIF HTTP 端口栏。源摄像机的账号由网关管理，HA 使用 AIX5 账号访问输出流。

![Home Assistant 中的多路视频、规则传感器与告警活动](img/homeassistant.png)

**规则动态同步需要配套组件。** 原生 ONVIF 集成可以自动新增事件传感器，但当前 HA 不会自动使用规则名称或移除已删除规则的实体。安装 [Edge AI ONVIF Rule Sync](home_assistant/README.md) 并选择已有网关后，组件会同步名称和删除；告警状态、视频和音频仍由原生 ONVIF 接收。

- 新增规则自动生成传感器，改名保留实体 ID，删除规则移除对应实体。
- 停用规则保留实体并清除告警；一条多目标规则仍只对应一个传感器。
- 同步使用完整 ONVIF 规则目录，网络或认证失败时保留现有实体。
- 组件复用原生 ONVIF 的设备账号，不需要额外 HA API Token。

| 播放端 | 视频 | 音频 |
|---|---|---|
| 网页 WebRTC | H.264 | Opus |
| Home Assistant / RTSP | H.264 | AAC，48 kHz 单声道 |

无音频输入时只提供视频轨道。已有部署升级后，成功登录一次 AIX5 网页即可初始化严格的 ONVIF 摘要凭据。兼容性已在 HA Core 2026.10.0 中验证；本项目未声明获得 ONVIF Profile S/T 认证。

## 架构与目录

```mermaid
flowchart LR
    C[ONVIF / RTSP 摄像机] --> D[VPU 硬件解码]
    D --> E[共享 H.264 编码]
    E --> W[WebRTC 网页预览]
    E --> R[MediaMTX RTSP 输出]
    D --> A[BPU 目标检测]
    A --> G[规则引擎]
    G --> L[SQLite + 事件截图]
    G --> O[ONVIF PullPoint]
    R --> H[Home Assistant]
    O --> H
```

详细设计见 [技术架构设计](AI视频分析应用-技术架构设计.md)。

```text
aix5_ai/          应用、媒体管线、规则、存储、ONVIF 与网页界面
native/           RDK X5 原生采集器和硬件编码器源码
home_assistant/   规则名称与实体删除同步组件及安装说明
deploy/           systemd 模板、安装脚本、MediaMTX 安装器
tests/            自动化回归测试
tools/            可复用的板端和 HA 验证工具
img/              README 展示图片
docs/             公开安装指南；本地诊断报告由 .gitignore 排除
```

## 设置与数据

- **时区**：默认东八区 `Asia/Shanghai`，事件显示为 `2026年10月18日 16时30分05秒`，原始记录和 ONVIF 时间使用 UTC。
- **分辨率**：默认 `960x540`，可切换为 `1920x1080`；网页和 HA 的输出遵循相同全局配置。
- **视频软件回退**：默认关闭，硬件不可用时重试并报错；启用后允许软件处理，可能降低可用通道数或播放性能。
- **事件保留**：默认 7 天，可选 3 / 7 / 30 天；默认截图容量上限 2048 MB。
- **账号**：一个应用账号，密码使用 Argon2；用户名与密码在系统设置中修改。
- **备份**：持久数据包括数据库、事件截图和 `.onvif-secret.key`。ONVIF 加密凭据恢复需要数据库与密钥配对。

系统设置中的文件占用卡片读取 `GET /api/storage/status`。点击清理时调用 `POST /api/storage/cleanup`，只处理应用识别的临时文件和不再被事件记录引用的截图；当前事件、数据库、账号和 ONVIF 密钥不会被清理。

事件存储没有固定条数上限，实际数量取决于触发频率、每张截图大小和保留策略。事件页面显示全库数量与当前筛选数量，每页显示 60 条，翻页可访问所有仍在保留期内的记录；“全部日期”可浏览完整库存。时间轴统计所选日期的全部匹配事件，不受当前页限制，今天显示至当前时间，历史日期显示全天。点击或拖动时间轴只是定位到该时段：列表仍显示当天全部事件，自动翻到包含该时段的页并滚动到对应卡片，时段内的事件加边框标记，上下相邻事件照常显示。需要只看某个时间范围时，使用上方的日期与起止时间筛选；导出沿用当前筛选条件，包含所有匹配记录。

应用面向可信局域网，默认 HTTP 与 RTSP 不提供传输层加密。运行时配置、账号、摄像机 URL、数据库和事件截图应保存在数据目录；这些内容不属于源码仓库。

## 开发与验证

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
```

测试使用临时数据库和模拟硬件，并包含本机 WebRTC 协议验证。真实 VPU 编解码和 BPU 推理需在板端验证。仓库保留测试源码与可复用工具，排除中间输出、实测快照、阶段报告和本地环境说明。

```bash
# RDK X5：合成帧编码与背压恢复，无需摄像机凭据
python tools/verify_native_stream.py
python tools/verify_native_backpressure.py
```

更多操作见 [安装与运维指南](docs/deployment.md) 和 [HA 组件说明](home_assistant/README.md)。

## 当前边界

- 面向最多 4 路摄像机的应用配置，实际吞吐取决于输入分辨率、帧率、编码 Profile、所选模型和观看连接数；不保证所有组合满帧。
- 多观看连接下 WebRTC 仍可能掉帧，AI 分析频率与视频播放频率分开配置。
- 特定 H.264 / H.265 码流可能超出 VPU 能力；默认不会隐式转为软件视频编解码。
- 烟火 / 烟雾模型尚未接入已验证的推理链，不能作为现成功能使用。
- HA 可能自动生成重启、校时等按钮，当前未实现的 ONVIF 操作会返回不支持错误。
- Home Assistant 统一通过 ONVIF 接入视频、音频和规则事件。

## 许可

项目采用 [MIT License](LICENSE)。MediaMTX 的许可保留在 [native/LICENSE.mediamtx](native/LICENSE.mediamtx)。板载 SDK、模型和其他依赖遵循各自许可，不随本仓库提供。
