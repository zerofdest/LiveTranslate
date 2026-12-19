# LiveTranslate — CrispASR 分支

[English](README.md) | [繁體中文](README.zh_hant.md) | **简体中文** | [日本語](README.ja.md)

适用于 Windows 的即时语音辨识与字幕翻译工具，透过 [CrispASR](https://github.com/CrispStrobe/CrispASR) 及 OpenAI 相容翻译 API 实现。

撷取直播、视频、游戏或语音聊天的音讯，交由独立运行的 ASR 服务进行辨识，再将译文显示于置顶字幕视窗。不需要修改播放器，也不需要虚拟音讯线。语音辨识与翻译均可在本地部署。

![Windows](https://img.shields.io/badge/Platform-Windows-0078d4)
![Python](https://img.shields.io/badge/Python-3.11--3.14-blue)
![ASR](https://img.shields.io/badge/ASR-CrispASR-orange)
![License](https://img.shields.io/badge/License-MIT-green)

本分支基于 [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) [shiwandehongbai/LiveTranslate](https://github.com/shiwandehongbai/LiveTranslate)，新增轻量化 CrispASR 用户端。

现已可借由CrispASR直接接入最新最热的[cohere-transcribe-2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0)与[cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano)
## 为什么使用 CrispASR？
[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
- **CrispASR 用户端无须 PyTorch。** 全新安装时仅需 `requirements.txt` 中的依赖，极大压缩下载体积，模型外requirements下载大小小于1G（包括CrispASR）。
- **独立的 ASR 推理服务。** 模型载入、CPU / GPU 推理及语音活动侦测（VAD）由 CrispASR 负责，LiveTranslate 则专注于音讯撷取、翻译与字幕呈现。主程序无须等待本地 ASR 权重载入。
- **大量 ASR 后端随时接入各种模型** 可使用相容的 CrispASR 语音辨识后端，包括但不限于cohere、phonon、whisper、parakeet等40多种。只要是支援 Realtime WebSocket、Server VAD 与 commit-only 辨识的后端均可兼容
- **服务器端断句。** FireRedVAD 负责侦测语音起止；持续说话时，LiveTranslate 可依可调整的最长语音时长主动发送 commit。
- 缺点：自定义化程度高，傻瓜化较低


## 功能特性
![LiveTranslate](docs/screenshot/zh.png)
- Windows WASAPI loopback 撷取默认或指定输出装置的音讯，支援麦克风混音及仅麦克风模式。
- 可自订的透明悬浮字幕与独立字幕视窗，支援原文、译文、置顶及鼠标穿透等选项。
- 翻译模型独立设定：ASR 原文历史上下文、JSON 输出、提示词范本、供应商专用思考模式控制与进阶 API 参数。
- 持续储存带时间戳的转录稿（原文、译文、双语），支援历史汇出及内置翻译基准测试。
- 支援英文、简中、繁中及日文四语言程序界面。

## 系统架构

```text
Windows 音讯 / 可选麦克风
        │  16 kHz PCM, WebSocket
        ▼
CrispASR Realtime API
        ├─ FireRedVAD（语音起止侦测）
        └─ ASR 模型（commit-only 辨识）
        │  最终辨识结果
        ▼
LiveTranslate ──── OpenAI 相容翻译 API
        │                    │
        └────────── 原文与译文
                          │
                悬浮字幕 / 独立字幕 / 转录稿
```

音讯持续撷取并以 Base64 编码的 16-bit little-endian 有号 PCM 透过 WebSocket 传输。仅最终辨识事件会进入翻译管线。CrispASR 可在同一台电脑或可连线的受信任主机上运行。

## 系统要求

| 项目 | 要求 |
| --- | --- |
| 操作系统 | Windows 10/11 |
| Python | 3.11–3.14；安装程序可透过 winget 提供 Python 3.12 安装选项 |
| ASR 服务 | 支援 Realtime WebSocket、Server VAD 及相容 commit-only ASR 后端的 CrispASR 版本 |
| 模型 | 相容的 ASR GGUF 及 FireRedVAD 模型 |
| 翻译 | 本地或远端 OpenAI 相容 API |
| GPU | 用户端无须 GPU；推理硬件及执行环境取决于 ASR 与翻译服务 |

## 快速开始

### 1. 安装 LiveTranslate

取得本分支的源代码并开启项目目录，执行 `install.bat`。

安装程序会侦测 Python、建立或重用 `.venv`、安装轻量用户端依赖并写入安装完成标记。CrispASR 模式会跳过 GPU 侦测与 PyTorch 安装，但不会代为安装 CrispASR 或模型。

<details>
<summary>使用 PowerShell 安装</summary>

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Mode crispasr
```

请使用 `install.bat` 或上述安装程序，而非仅执行 `pip install`，因为 `start.bat` 会检查安装完成标记。

</details>

### 2. 下载 CrispASR 及模型

从 [CrispASR Releases](https://github.com/CrispStrobe/CrispASR/releases/latest) 下载适用的执行档及相应 GGUF 模型（包括 FireRedVAD）。许多已转换的模型可在 [CrispStrobe 的 Hugging Face 页面](https://huggingface.co/cstr) 取得。

| ASR 模型 | 参数量 | note | 
| --- | ---: | --- |
| [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF) | 0.6B | 低延迟日语最强(30-200ms,一般都100ms-) |
| [Cohere Transcribe 2.0 Nano](https://huggingface.co/cstr/cohere-transcribe-2.0-nano-GGUF) | 0.5B | 低延迟日语之外多语言最强 |
| [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF) | 2B | 目前中高延迟多语言最高准确率(100ms-400ms,主要在100ms与200ms，长句延迟不稳定) |

Q8 量化优先。

### 3. 启动 ASR 服务

以下为使用 Haas-ja 辨识日语的 PowerShell 示例，请将执行档及模型路径替换为自己的实际路径：

```powershell
& "C:\CrispASR\crispasr.exe" --server --backend haas -m "C:\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "C:\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081
```

使用 `--backend cohere_v2` 的多语言示例见 [`_start.multi.bat`](_start.multi.bat)。请确认所使用的 CrispASR 版本支援对应后端与启动参数。

| 参数 | 用途 |
| --- | --- |
| `--vad --vad-model ...` | 启用服务器端 FireRedVAD |
| `-vt 0.6` | 语音侦测阈值；误判多则调高，漏判多则调低 |
| `-vsd 300` | 最短静音时长（ms）；过早断句则调高，需要更快断句则调低 |
| `--port 8080` | 此示例的 HTTP 服务连接埠 |
| `--ws-port 8081` | WebSocket 基础连接埠；Realtime 端点使用 **8082** |

### 4. 启动 LiveTranslate 并连线

执行 `start.bat` 连接 CrispASR。首次启动时，LiveTranslate 会提示设定翻译 API。

在 **Settings → VAD / ASR（设定 → VAD / 语音辨识）** 中确认：

| 栏位 | 设定值 |
| --- | --- |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |
| Max speech | `8.0 s`（默认） |

> 此启动方式的 Realtime API 连接埠为 `--ws-port + 1`。请使用 `/v1/realtime`，不要填入 HTTP 端点或 8081。

选择系统默认或指定音讯输出装置（亦可停用系统音讯、单独使用麦克风）、来源语言提示及翻译目标，视需要开始或恢复撷取。ASR 状态会显示连线中、已连线（FireRedVAD）或已断线。

### 5. 设定翻译 API

在 **Settings → Translation（设定 → 翻译）** 中新增或编辑模型设定，再将其选为作用中的模型。

| 栏位 | 示例 |
| --- | --- |
| API Base | `http://127.0.0.1:1234/v1` |
| API Key | 服务使用的密钥（本地服务可填入其接受的占位值） |
| Model | 翻译服务提供的模型 ID |
| Proxy | `none`、`system` 或自订代理网址 |

翻译服务须独立启动。

本地部署的翻译模型推荐:
- [plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf) 
日与其他互译显然无脑plamo-3。英译中亦建议plamo-3，其他翻译情况未经测试。已知欧洲语言适配较差
- [plamo-3-translate-0.8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-0.8b-GGUF/resolve/main/plamo-3-translate-0.8b-Q4_K_M.gguf?download=true) — 与 2B 使用相同的本地配置默认值的小型模型。
- [plamo-3-translate-8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-8b-GGUF/resolve/main/plamo-3-translate-8b-Q4_K_M.gguf?download=true) — 与 2B 使用相同的本地配置默认值的大型模型。
- [Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)
在plamo-3遇到翻译效果较差的语种时用于补强
- [Hy-MT3-1.8B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/resolve/main/Hy-MT3-1.8B-Q4_K_M.gguf?download=true)
- [Hy-MT3-7B-Q8_0](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q8_0.gguf?download=true)
- [Hy-MT3-7B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q4_K_M.gguf?download=true)

四款 Hy-MT3 共用相同的提示词配置和默认采样参数。同参数量的 Q8_0 与 Q4_K_M 共用采样设置，1.8B 与 7B 独立保存。

须使用能提供相容 Chat Completions API 并遵循模型提示词格式的推理服务或转接程序。

**隐私与安全：** 本地推理端点应限制于受信任的网络；使用远端 ASR 时会传送音讯，使用远端翻译时则会传送文字及设定的上下文。请替换示例 API 密钥，勿将真实密钥公开于设定档或源代码。

### 一键启动（推荐）

[`_start.ja.bat`](_start.ja.bat) 与 [`_start.multi.bat`](_start.multi.bat) 为日语及多语言配置的 Windows Terminal 启动示例，会在独立分页启动 LiveTranslate、CrispASR 及外部翻译转接服务。使用前须修改执行档路径、模型档案与翻译启动命令；Windows Terminal 及脚本引用的外部翻译转接程序并未随项目附带。不使用这些脚本时，可手动启动各项服务。
## 语音分段与辨识机制

CrispASR 在服务器端侦测语音起止，并按静音区间分段。

**Max speech（最长语音时长）**：在 `Settings → VAD / ASR → Timing` 中调整，默认 `8.0 s`，范围 `2.0–30.0 s`，可在运行期间点击 Confirm 应用。未点击 Confirm 就关闭 Settings 时，所有未确认的设置更改均会丢弃。收到 `speech_started` 事件后，用户端依已传送的音讯长度计算当前语音片段时长。若先侦测到自然语音结束，则由服务器提交片段；若持续说话直至达到上限，LiveTranslate 会主动发送 `input_audio_buffer.commit`。此参数控制断句，而非保证端到端延迟。

**Commit-only ASR**：用户端要求 `session.created` 事件包含 `server_vad: true`，并拒绝 `partial_transcription: true`。只处理 `conversation.item.input_audio_transcription.completed`，忽略增量文字事件。只在 ASR 分段完成后发起翻译请求，并在完整译文返回后一次显示。

**来源语言**：悬浮窗选择的来源语言仅作为翻译提示，不会传入 CrispASR，也不会用来筛选 ASR 结果。辨识语言须透过服务器或模型本身的设定控制。用户端不会读取服务器辨识出的语言标签；若选择的来源与目标语言相同，可能直接跳过翻译。

## 字幕显示时间

独立字幕视窗根据译文长度动态决定最短显示时间，以避免短时间内连续收到辨识及翻译结果时，字幕切换过快而影响阅读。

默认设定如下：

| 译文长度 | 最短显示时间 |
|---|---:|
| 短句（少于 5 字元） | 500 ms |
| 中句（5–29 字元） | 2000 ms |
| 长句（30 字元及以上） | 4500 ms |

- **长度判定**：以已启用的译文行中最长的译文为准，包含空格及标点符号，而非原文长度。
- **延迟切换**：当前字幕未达最短显示时间时，延迟显示下一句字幕。
- **防止积压**：等待期间若收到更新的字幕，则以最新字幕取代尚未显示的字幕，避免因连续排队造成延迟累积。
- **自动隐藏**：默认在最后一次字幕更新后 5 秒自动隐藏，淡出动画时长为 300 ms。设为 0 可停用自动隐藏。
- **自订设定**：可于**控制面板的字幕设定**中调整两级译文长度阈值、三段最短显示时间、自动隐藏时间及动画效果。

最短显示时间仅限制字幕切换，不会阻塞 ASR 或翻译流程。被跳过的字幕不会因此从转录历史中删除。若自动隐藏时间短于最短显示时间，字幕仍可能提前隐藏。
## 音讯撷取与字幕输出

- **系统音讯**：在 `Settings → VAD / ASR → Audio` 中选择系统默认或指定输出装置，透过 WASAPI loopback 撷取该装置的混合音讯。
- **麦克风**：可独立选择系统默认或指定输入装置，与系统音讯混合；若仅需麦克风，将 Audio 设为 Disabled（停用）并启用麦克风。
- **音源切换**：支援运行期间切换音讯装置，切换时清除旧音源的待处理音讯伫列。
- **转录稿**：启用时（默认开启），带时间戳的文字会持续写入 `data/transcripts/` 下的三个档案。可在 转录稿页面设定持续储存，透过字幕设定调整样式，并使用悬浮窗或系统匣选单汇出历史。

> 从旧版升级时，请重新确认音讯装置设定。已不支援的旧音源识别值若仍被使用，可能回退至其他 WASAPI loopback 装置；请勿在确认音源前开始撷取。

## 常见问题

| 问题 | 排查方式 |
| --- | --- |
| 找不到虚拟环境或安装未完成 | 执行 `install.bat`。 |
| CrispASR 持续显示断线 | 启动服务器，确认主机、Realtime 连接埠及 `/v1/realtime` 路径。 |
| Server VAD 未启用或侦测失败 | 启用 `--vad`，确认 FireRedVAD 模型路径及服务器日志。 |
| Partial transcription 被拒绝 | 选择相容的 commit-only 后端或服务器设定。 |
| 断句过多或过慢 | 调整 `-vt`、`-vsd` 与 `Max speech`，分别观察 ASR 与翻译延迟。 |
| 有原文但翻译失败 | 确认翻译 API、密钥、模型 ID、提示词及 token 预算。 |
| 辨识语言错误 | 检查服务器或模型的语言设定，悬浮窗的来源语言不会限制 CrispASR 辨识。 |
| 推理过慢导致音讯遗失或重连 | 检查服务器日志与模型速度；待传音讯伫列超过 12 秒时，用户端会重连。连线异常期间的缓冲音讯可能被丢弃。 |

## 文件与开发

- [项目结构与升级指南](docs/project_structure.md)。
- 原有更新日志：[English](livetranslate/resources/changelog/en.md) · [中文](livetranslate/resources/changelog/zh.md)
- 主要模组：`livetranslate/asr/crispasr.py`（WebSocket 用户端）、`livetranslate/audio/capture.py`（WASAPI）、`livetranslate/pipeline/controller.py`（管线）、`livetranslate/translation/translator.py`（翻译）、`livetranslate/ui/overlay.py` / `livetranslate/ui/subtitle_window.py`（字幕界面）、`livetranslate/storage/transcripts.py`（持续储存）。

安装用户端依赖及 pytest 后，可执行针对 CrispASR 的回归测试：

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/integration/test_crispasr.py
```

## 致谢

- [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) — 原始项目（MIT）。
- [CrispASR](https://github.com/CrispStrobe/CrispASR) — ASR 与 VAD 推理框架（MIT）。

## 授权

LiveTranslate 采用 [MIT License](LICENSE)。

可选下载的第三方组件各自适用其授权：CrispASR 与 Silero VAD v6.3（MIT）；Hy-MT3、Cohere Transcribe 2、Cohere Transcribe 2 Nano 与 Haas-ja-v1.0（Apache-2.0）；PLaMo 3 Translate（PLaMo Community License，商业使用另有条件）。

上游项目归属、模型来源及授权详情请参阅 [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt)。LiveTranslate 的 MIT 授权不取代第三方组件的授权或使用条款。
