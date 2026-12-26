# LiveTranslate
> [CrispASR](https://github.com/CrispStrobe/CrispASR) 分支  
> **单个 C++ 可执行文件，集成 154 个后端，其中 73 个为 TTS 引擎，支持多语言文本翻译，无 Python 依赖。**

[English](README.md) · [繁體中文](README.zh_hant.md) · **简体中文** · [日本語](README.ja.md)

LiveTranslate 可采集 Windows 的系统播放音频、麦克风音频，也可同时采集两者，在本地识别语音，并在桌面或 OBS 场景中显示原文和译文。

## 主要特点

- **约 3 秒启动。** 完成首次设置后，日常启动约需 3 秒。
- **使用前沿模型，在本地完成语音识别和翻译。**
  - VAD 与 ASR 模型由 CrispASR 提供，理论上还可接入 40 多种后端。
  - VAD 以流式方式运行，对 Silero VAD 6.3 与 Euphon VAD-R 的输出取平均。Cohere 2 用单个模型识别多种语言，日语可用专用的 Haas-ja v1.5。
  - 翻译模型通过 llama.cpp 在本地启动。PLaMo 3 Translate 2B 负责主要语言间的互译，Hy-MT3 1.8B 扩展对更多小语种的支持。
  - 翻译模型支持一键启动，并提供 OpenAI 兼容接口，可接入大多数外部翻译工具。项目专门适配了 [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)，可直接翻译直播聊天中的文字。
- **Periodic 模式无需等待静音即可断句。** 即使多人连续说话，也能及时切分并跟上语速，同时兼顾识别准确率。
- **支持麦克风输入和 OBS 直播推流。**

## 支持语言

LiveTranslate 为语音识别和翻译分别提供独立的语言菜单。

| 模型 | LiveTranslate 可选语言 |
| --- | --- |
| **Cohere Transcribe 2／2 Nano** · 14 种识别语言 | 日语 `ja`、英语 `en`、中文 `zh`、韩语 `ko`、法语 `fr`、德语 `de`、西班牙语 `es`、葡萄牙语 `pt`、意大利语 `it`、荷兰语 `nl`、波兰语 `pl`、希腊语 `el`、阿拉伯语 `ar`、越南语 `vi`。也可选择自动检测 `auto`。 |
| **Haas-ja v1.5** · 1 种识别语言 | 日语 `ja`。 |
| **PLaMo 3 Translate** · 15 个翻译目标 | 日语 `ja`、英语 `en`、简体中文 `zh-hans`、繁體中文 `zh-hant`、韩语 `ko`、阿拉伯语 `ar`、德语 `de`、西班牙语 `es`、法语 `fr`、印度尼西亚语 `id`、意大利语 `it`、荷兰语 `nl`、俄语 `ru`、泰语 `th`、越南语 `vi`。 |
| **Hy-MT3** · 33 个翻译目标 | 简体中文 `zh-hans`、繁體中文 `zh-hant`、英语 `en`、日语 `ja`、韩语 `ko`、法语 `fr`、德语 `de`、意大利语 `it`、西班牙语 `es`、葡萄牙语 `pt`、俄语 `ru`、波兰语 `pl`、捷克语 `cs`、荷兰语 `nl`、乌克兰语 `uk`、阿拉伯语 `ar`、波斯语 `fa`、土耳其语 `tr`、希伯来语 `he`、印地语 `hi`、孟加拉语 `bn`、乌尔都语 `ur`、古吉拉特语 `gu`、泰米尔语 `ta`、泰卢固语 `te`、马拉地语 `mr`、越南语 `vi`、泰语 `th`、马来语 `ms`、印度尼西亚语 `id`、菲律宾语 `tl`、高棉语 `km`、缅甸语 `my`。 |

- **语音识别。** Cohere 对普通话、希腊语、阿拉伯语和荷兰语的识别表现相对较弱。Haas-ja v1.5 的日语识别表现尤其好。
- **PLaMo 3 Translate。** 项目内置的语言选项只保留了表现较好的语言。中文、日语和英语之间的互译表现良好，涉及俄语的翻译相对较弱。
- **Hy-MT3。** 涉及泰米尔语 `ta`、马拉地语 `mr`、乌尔都语 `ur`、缅甸语 `my`、高棉语 `km` 和泰卢固语 `te` 的翻译相对较弱。

## 快速开始

1. 从 [Releases](https://github.com/zerofdest/LiveTranslate/releases) 下载并解压 `Livetranslate-Windows-x64.zip`，运行 `LiveTranslate.exe`。若要从源代码运行，请参阅[从源代码启动](docs/INSTALLATION.md#run-from-source)。
2. 首次启动时选择**快速设置**，等待 GPU 检测完成后点击**下载**。LiveTranslate 会根据硬件选择 CrispASR v0.8.62、llama.cpp b13141 和模型，并下载 Silero 与 Euphon。若要沿用现有运行环境或使用外部翻译服务，请选择 **Custom（自定义）**。
3. 若选择自定义，请在**设置 → VAD / ASR** 中指定 CrispASR 目录、ASR 模型和存放两个 VAD 模型文件的目录。接着选择播放设备、麦克风，或同时使用两者。
4. 若要手动配置本地翻译，请在**设置 → 翻译**中选择 **llama.cpp Local**，指定 llama.cpp 与 GGUF 模型所在的目录。若已有翻译服务，选择 **OpenAI-compatible API**，填入 API 基础地址、模型 ID 和服务要求的 API 密钥。选择源语言与目标语言后点击**确认**，播放音频或对着麦克风说话，检查字幕是否正常显示。

## Custom

### 如何选择 Windows x64 运行包

**先看显卡型号，再看驱动版本。CrispASR 和 llama.cpp 可以分别选择不同的后端。** CrispASR 的 `cuda13.zip` 使用 CUDA 13.0，llama.cpp b13141 的 CUDA 13 包使用 13.5。NVIDIA 用户可运行 `nvidia-smi` 查看显卡型号及 `CUDA Version`（新版显示 `CUDA UMD Version`）。该字段显示驱动支持的 CUDA 版本。

下表列出文件名后缀。CrispASR 的 Windows x64 ZIP 包以 `crispasr-windows-x86_64-` 开头，llama.cpp 以 `llama-b13141-bin-win-` 开头。请选用 CrispASR v0.8.62 或更新版本，以使用 Haas-ja v1.5 以及 Silero VAD 6.3 与 Euphon VAD-R 的输出平均功能。

#### NVIDIA 显卡

**如果驱动支持的 CUDA 版本低于 13.0，通常建议更新驱动。新版驱动支持更新的 CUDA，CUDA 13 发布包的体积也更小。**

| 显卡与驱动 | CrispASR 首选 | llama.cpp 首选 |
| --- | --- | --- |
| **RTX 50 系列**，例如 5060、5070 Ti、5090，驱动支持 **CUDA 13.5 及以上** | `cuda13.zip` | `cuda-13.5-x64.zip` |
| **RTX 50 系列**，驱动支持 **CUDA 13.0–13.4** | `cuda13.zip` | 无法更新驱动时先用 `vulkan-x64.zip`。如果想用 CUDA，可实测 13.5 包的次版本兼容性。 |
| **RTX 50 系列**，驱动仍为 **CUDA 12.8–12.9** | `cuda.zip`，内含 CUDA 12.8，支持 Blackwell | `vulkan-x64.zip`。更新到支持 CUDA 13.5 的驱动后，再选择 CUDA 13.5 包。 |
| **GTX 16／RTX 20、30、40 系列**，驱动支持 **CUDA 13.5 及以上** | `cuda13.zip` | `cuda-13.5-x64.zip`。已稳定使用 12.4 的电脑可继续沿用。 |
| **同上**，驱动支持 **CUDA 13.0–13.4** | `cuda13.zip` | 可先用 `cuda-12.4-x64.zip`。如果想用 13.5，可在同一个驱动版本上实测。 |
| **同上**，驱动仍为 **CUDA 12.x** | **12.8 及以上**选 `cuda.zip`。**12.6 至低于 12.8** 选 `cuda126.zip`。**12.4–12.5** 且无法更新时，先选 `vulkan.zip`。 | 驱动支持 **12.4 及以上**时选 `cuda-12.4-x64.zip`。驱动更旧且无法更新时，先用 `vulkan-x64.zip`。 |
| **GTX 10 系列（Pascal）或 TITAN V（Volta）** | 驱动支持 **12.8 及以上**时选 `cuda.zip`，支持 **12.6 至低于 12.8** 时选 `cuda126.zip`。更旧的驱动可先试 Vulkan。 | `cuda-12.4-x64.zip`。确认能在显卡上完成推理，失败则改用 `vulkan-x64.zip`。 |
| **GTX 750 Ti、GTX 960 等 Maxwell 显卡** | 显卡驱动支持 Vulkan 计算时选 `vulkan.zip`，否则使用 CPU。CrispASR 的 Windows CUDA 12 预编译包最低支持 Pascal 架构。 | 先用 `vulkan-x64.zip`。Vulkan 不可用时选 `cpu-x64.zip`。 |

**支持 CUDA 13.0–13.4 的驱动有可能运行 13.5 包。** NVIDIA 将 CUDA 13.5 对应到 **R620** 驱动，并允许 **R580 起**的 13.x 驱动在一定条件下运行同一代 CUDA 的较新程序。如果程序依赖新版驱动功能，或需要旧驱动即时编译较新的 PTX，仍可能失败。RTX 50 还涉及 GPU 架构兼容性。CUDA 12.4 无法原生编译 Blackwell 内核，能否通过兼容的 PTX 运行取决于发布包的构建方式，因此 RTX 50 优先选 CUDA 13.5 或 Vulkan。GTX 10 等旧显卡即使显示 CUDA 13，也应继续使用支持其架构的 CUDA 12 包。

> **CrispASR CUDA。** 首次安装请选择 `cuda.zip`、`cuda126.zip` 或 `cuda13.zip` 的完整版本，其中包含对应的 CUDA 运行时 DLL。`-non-cuda.zip` 是省略这些 DLL 的精简包，适合已备好同版本 DLL 的用户。CUDA 12.6 与 12.8 的 DLL 文件名相同，请分别搭配对应的发布包。

#### AMD、Intel 与纯 CPU 电脑

| 常见硬件 | CrispASR 首选 | llama.cpp 首选 |
| --- | --- | --- |
| **AMD RX 6600／6700 XT／6800 XT** | `vulkan.zip`，使用 AMD 显卡驱动 | `vulkan-x64.zip` |
| **AMD RX 7800 XT／7900 XTX／9070 XT** | `vulkan.zip` | 先用 `vulkan-x64.zip`。若显卡和驱动支持 `rocm-10.0-x64.zip`，可用准备运行的翻译模型比较延迟。 |
| **Intel Arc A750／A770／B580** | `vulkan.zip`，使用 Intel 显卡驱动 | 先用 `vulkan-x64.zip`。Windows 11 上也可比较 `sycl-x64.zip`，尤其是在 Vulkan 遇到兼容性或速度问题时。 |
| **只有较新的核显**，例如 Radeon 780M／890M、Core Ultra 内置的 Arc | 可先用 `vulkan.zip`。共享内存紧张时，让 ASR 使用 CPU。 | 先用 `vulkan-x64.zip` 搭配较小的翻译模型。若核显推理延迟较高，改用 `cpu-x64.zip`。 |
| **旧款 Intel UHD、没有可用 GPU，或只想使用 CPU** | 支持 AVX2、FMA 的 CPU 用 `cpu.zip`。旧款 CPU 选 `cpu-legacy.zip`。两者均需搭配对应版本的 DLL。 | `cpu-x64.zip` |

对 AMD 和 Intel 显卡而言，**Vulkan 较容易部署**。ROCm 与 SYCL 的表现会随驱动、模型和量化版本而变化。对比时请使用同一个 GGUF 文件，测量 LiveTranslate 实际翻译短句的延迟。Intel 的 `openvino-2026.5-x64.zip` 默认使用 CPU，确认目标模型与 GPU／NPU 兼容后再选。

## OBS 与 YouTubeLiveChatFlusher

- **OBS。** 在**设置 → 字幕**中启用 OBS 字幕并应用设置。在 OBS 中添加**浏览器源**，粘贴 LiveTranslate 显示的本地地址（默认 `http://127.0.0.1:8765/`）。源尺寸可先设为 **1920 × 300**，并将字幕源置于视频源上方。隐藏桌面字幕窗口后，OBS 字幕仍能独立运行。
- **YouTubeLiveChatFlusher。** 启动内置的本地翻译模型后，在**设置 → 翻译**中复制完整的 Chat Completions 地址。在 Flusher 中选择 **POST**、**OpenAI-compatible API** 和 **OpenAI** 响应格式，粘贴该地址，并以 `flusher` 作为 API 密钥。若工具要求模型 ID，请填入当前选用的模型。在 LiveTranslate 中设置翻译语言。其他 OpenAI 兼容工具可使用以 `/v1` 结尾的基础地址，以及 `GET /v1/models` 列出的模型 ID。Hy-MT3 的网关端口可能会在重启后变化，届时请重新复制地址。[详细设置](docs/INSTALLATION.md)
  - **接入 YouTubeLiveChatFlusher 或多个翻译工具时，建议将 `--parallel` 设为 4。**

## 模型评测与基准测试

项目报告涵盖 **PLaMo 3 Translate 2B 与 Hy-MT3 1.8B 的对比**、**历史上下文的格式**，以及使用 **0、3、6 或 8 段历史原文**的差异。在项目的日语直播译为繁体中文的测试中，PLaMo 3 2B 的译文更稳定。若用 PLaMo 翻译同类内容，可先使用前 3 段原文。[基准测试索引](docs/benchmark/README.md)

## 参数设置

除非你清楚调整的影响，否则请保留 Periodic 模式下的默认最短静音时长。

| 参数 | 用途 |
| --- | --- |
| VAD 正／负阈值 | 达到正阈值时进入语音状态，低于负阈值时开始检查语音是否结束。默认分别为 0.50／0.35。 |
| 最短语音／最短静音 | 过滤短暂的声响，并在静音持续足够长的时间后确认语音结束。默认最短语音为 320 ms。Periodic 模式的最短静音为 1000 ms，按静音断句的模式为 250 ms。 |
| Periodic ASR／间隔／Max speech | 新一轮语音开始 2 秒后首次检查，随后按设定间隔检查（默认 2000 ms）。Max speech 限制当前窗口的时长，Periodic 模式默认 10 秒，按静音断句的模式为 5 秒。 |
| 按语言指定 ASR 模型 | 日语默认使用 Haas-ja v1.5。其他语言和自动识别使用指定的多语言模型。Cohere Nano 的模型文件较小。 |
| Context size／Max generation／Parallel | 分别控制 llama.cpp 的上下文容量、每次请求最多生成的 token 数和服务器并行槽位。本地默认值分别为 768 tokens、384 tokens 和 1 个槽位。 |
| Port／Cache RAM／Timeout | 分别设置本地端口、llama.cpp 提示词缓存可用的内存上限，以及翻译请求的等待时间。PLaMo 网关默认使用端口 9999。Hy-MT3 的端口设置用于推理服务器，网关另用一个端口。 |
| 历史原文／术语表／提示词／采样 | 分别控制前文、用词、翻译指令和输出的变化程度。内置的本地翻译默认使用前 3 段原文（[查看评测](docs/benchmark/plamo_history_values.en.md)）。可用选项因后端和模型而异。 |
| 字幕图层与样式 | 选择原文与译文图层、额外的目标语言、字体、布局、显示时长和 OBS 输出。 |

完整字段、默认值和可调范围请参阅[参数设置参考](docs/SETTINGS.md)。

## 技术文档

- [架构与程序流程](docs/ARCHITECTURE.md)介绍音频采集、原生推理、Periodic 分段、翻译路由、设置应用和字幕同步。
- [安装与集成](docs/INSTALLATION.md)介绍运行包选择、从源代码启动、翻译网关，以及 Flusher 和 OBS 的设置方法。
- [参数设置参考](docs/SETTINGS.md)逐项介绍 VAD、ASR、本地模型、API、术语表和显示选项。

## 致谢

- [CrispASR](https://github.com/CrispStrobe/CrispASR) 提供原生语音识别和 VAD。项目使用 [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF)、[Haas-ja](https://huggingface.co/cstr/Haas-ja-v1.5-GGUF)、[Silero VAD](https://github.com/snakers4/silero-vad) 和 [Euphon VAD-R](https://huggingface.co/tetiai/euphon-vad-r-GGUF)。
- [llama.cpp](https://github.com/ggml-org/llama.cpp) 运行 [Preferred Networks 的 PLaMo 3 Translate](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) 和 [腾讯混元的 Hy-MT3](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF)。
- 桌面界面使用 [Tauri](https://tauri.app/) 和 [Vue](https://vuejs.org/)。音频处理使用 [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) 及参考 [SpeexDSP](https://github.com/xiph/speexdsp) 实现的重采样器。字幕与文本翻译可分别集成 [OBS Studio](https://obsproject.com/) 和 [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)。

## 许可证

LiveTranslate 采用 [BSD 3-Clause License](LICENSE)。第三方运行环境、库和模型权重适用[各自的许可证](THIRD-PARTY-NOTICES.txt)。
