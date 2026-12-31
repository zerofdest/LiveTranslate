# LiveTranslate
> [CrispASR](https://github.com/CrispStrobe/CrispASR) 分支
**One C++ binary, 154 backends — 73 of them TTS engines — plus multilingual text translation, zero Python dependencies.**

[English](README.md) · **繁體中文** · [简体中文](README.zh.md) · [日本语](README.ja.md)

基于撷取 Windows 的系统播放音讯或麦克风音讯的即时翻译字幕

## 主要特点

- **全模型+UI 3 秒启动。** 
- **Vue 3 + Tauri 2 轻量 WebUI, 23MB zip**
- **最前沿模型，本机语音识别与翻译一条龙。** 
  - 借由 CrispASR 内置所有vad与asr相关模型，理论上另有执40多种backend可接入。
  - VAD采用 Silero VAD 6.3 + Euphon VAD-R 平均streaming，Cohere 2 一模型多语识别，日语特化另Haas-ja v1.5
  - 借由 llama.cpp 自带启动翻译模型，PLaMo 3 Translate 2B 解决主要语言互译， Hy-MT3 1.8B 扩展冷门多语种 
  - 翻译模型一键启动兼容主流openai接口，适配绝大多数外部翻译项目工具。特别适配[YoutubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)，直翻直播现有文本
- **不依赖沉默间隔的 Periodic 模式断句** 不必像streaming asr那样降低准确率的同时、多人说话不断仍能保障断句与跟上节奏。
- **支持麦克风输入与obs直播推流** 

## 支援语言

语音识别与翻译在 LiveTranslate 中各有独立的语言菜单。

| 模型 | LiveTranslate 可选语言 |
| --- | --- |
| **Cohere Transcribe 2／2 Nano** · 14 种辨识语言 | 日语 `ja`、英语 `en`、中文 `zh`、韩语 `ko`、法语 `fr`、德语 `de`、西班牙语 `es`、葡萄牙语 `pt`、意大利语 `it`、荷兰语 `nl`、波兰语 `pl`、希腊语 `el`、阿拉伯语 `ar`、越南语 `vi`。另可选自动侦测 `auto`。 |
| **Haas-ja v1.5** · 1 种辨识语言 | 日语 `ja`。 |
| **PLaMo 3 Translate** · 15 个翻译目标 | 日语 `ja`、英语 `en`、简体中文 `zh-hans`、繁体中文 `zh-hant`、韩语 `ko`、阿拉伯语 `ar`、德语 `de`、西班牙语 `es`、法语 `fr`、印尼语 `id`、意大利语 `it`、荷兰语 `nl`、俄语 `ru`、泰语 `th`、越南语 `vi`。 |
| **Hy-MT3** · 33 个翻译目标 | 简体中文 `zh-hans`、繁体中文 `zh-hant`、英语 `en`、日语 `ja`、韩语 `ko`、法语 `fr`、德语 `de`、意大利语 `it`、西班牙语 `es`、葡萄牙语 `pt`、俄语 `ru`、波兰语 `pl`、捷克语 `cs`、荷兰语 `nl`、乌克兰语 `uk`、阿拉伯语 `ar`、波斯语 `fa`、土耳其语 `tr`、希伯来语 `he`、印地语 `hi`、孟加拉语 `bn`、乌尔都语 `ur`、古吉拉特语 `gu`、泰米尔语 `ta`、泰卢固语 `te`、马拉地语 `mr`、越南语 `vi`、泰语 `th`、马来语 `ms`、印尼语 `id`、菲律宾语 `tl`、高棉语 `km`、缅甸语 `my`。 |

- **语音识别。** Cohere 对普通话、希腊语、阿拉伯语和荷兰语的辨识表现相对较弱。Haas-ja v1.5 的日语辨识表现尤其好。
- **PLaMo 3 Translate。** 本项目内置语言选项只保留了效果较好者。中文、日语和英语之间的互译表现良好，涉及俄语的翻译仍相对较弱。
- **Hy-MT3。** 涉及泰米尔语 `ta`、马拉地语 `mr`、乌尔都语 `ur`、缅甸语 `my`、高棉语 `km`、泰卢固语 `te` 的翻译相对较弱。

## 快速开始

1. 从 [Releases](https://github.com/zerofdest/LiveTranslate/releases) 下载并解压缩 `Livetranslate-Windows-x64.zip`，执行 `LiveTranslate.exe`。若从源代码执行，请见[源代码启动方式](docs/INSTALLATION.md#run-from-source)。
2. 快速配置仅适用于单张主流消费级独立显卡，例如 NVIDIA RTX 20 系列及以上或 AMD Radeon 独显，会自动下载运行包和模型。双显卡、多套驱动、核显、需要自行优化性能等复杂情况，建议选择「自定义」。 GPU 检测完成后，选择日语特化或多语言通用，再按**下载**。
   可选择同时下载的文件数（默认 4）。快速配置依次检查默认目录、`CRISPASR_PATH`、`LLAMA_CPP_PATH` 或 `LLAMA_PATH`，再检查 `PATH`，分别沿用符合要求的引擎。如需安装 CUDA 版 llama.cpp，对应的 `cudart` 包始终紧跟在 llama.cpp ZIP 之后。
3. 若选择自订，请在**设定 → VAD / ASR** 指定 CrispASR 目录、ASR 与两个 VAD 模型文件共用的模型路径，以及 ASR 模型。可使用各模型旁的下载按钮下载模型。接着选择播放装置、麦克风，或同时使用两者。
4. 若要手动设定本机翻译，请在**设定 → 翻译**选择 **llama.cpp Local**，指定 llama.cpp 与 GGUF 模型的目录。若已有翻译服务，选择 **OpenAI-compatible API**，填入 API 基础网址、模型 ID，以及服务要求的 API 密钥。选择原文与目标语言后按下**确认**，再播放音讯或对麦克风说话以确认字幕。

## Custom
### Windows x64 执行套件怎么选

**先看显卡型号，再看驱动版本。CrispASR 和 llama.cpp 可以各选不同的后端。** CrispASR 的 `crispasr-windows-x86_64-cuda13.zip` 使用 CUDA 13.0，llama.cpp b13368 的 CUDA 13 套件使用 13.5。NVIDIA 用户可执行 `nvidia-smi`，查看显卡型号及 `CUDA Version`（新版显示 `CUDA UMD Version`）。这个栏位显示驱动所支援的 CUDA 版本。

下表列的是档名后缀。CrispASR 的 Windows x64 ZIP 以 `crispasr-windows-x86_64-` 开头。llama.cpp 以 `llama-b13368-bin-win-` 开头。CrispASR 请选含v0.8.62及以后的版本（这个版本才支持haas-ja-v1.5与Silero VAD 6.3 + Euphon VAD-R 平均）。

#### NVIDIA 显卡

**一般如果驱动版本低于13.0就推荐更新，一个是版本新，其二cu13的发行包体积小得多，其三CrispASR的一个cuda13.zip就包括CLI与LIB不用像其他包一样还得分开下**
| 显卡与驱动 | CrispASR 首选 | llama.cpp 首选 |
| --- | --- | --- |
| **RTX 50 系列**，例如 5060、5070 Ti、5090，驱动支持 **CUDA 13.5 以上** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip` |
| **RTX 50 系列**，驱动目前只能用 **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | 无法更新驱动时先用 `vulkan-x64.zip`。想用 CUDA，可实测 13.5 套件的次版本兼容性。 |
| **RTX 50 系列**，驱动仍在 **CUDA 12.8–12.9** | `libcrispasr-windows-x86_64-cuda.tar.gz`，内含 CUDA 12.8，支持 Blackwell | `vulkan-x64.zip`。更新至支持 CUDA 13.5 的驱动后，再选 CUDA 13.5 套件。 |
| **GTX 16／RTX 20、30、40 系列**，驱动支持 **CUDA 13.5 以上** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip`。已稳定使用 12.4 的电脑可继续沿用。 |
| **同上**，驱动支持 **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-12.4-x64.zip` 是稳妥的起点。想用 13.5，可在相同驱动下实测。 |
| **同上**，驱动仍在 **CUDA 12.x** | **12.8 起**选 `libcrispasr-windows-x86_64-cuda.tar.gz`。**12.6 至低于 12.8** 选 `libcrispasr-windows-x86_64-cuda126.tar.gz`。**12.4–12.5** 且无法更新时，先选 `libcrispasr-windows-x86_64-vulkan.tar.gz`。 | 驱动支持 **12.4 以上**选 `cuda-12.4-x64.zip`。更旧且无法更新时，先用 `vulkan-x64.zip`。 |
| **GTX 10 系列（Pascal）或 TITAN V（Volta）** | 驱动支持 **12.8 以上**选 `libcrispasr-windows-x86_64-cuda.tar.gz`，支援 **12.6 至低于 12.8** 选 `libcrispasr-windows-x86_64-cuda126.tar.gz`。更旧的驱动可先试 Vulkan。 | `cuda-12.4-x64.zip`，确认能在显卡上完成推论。失败就改用 `vulkan-x64.zip`。 |
| **GTX 750 Ti、GTX 960 等 Maxwell 显卡** | 显示驱动能提供 Vulkan 运算时选 `libcrispasr-windows-x86_64-vulkan.tar.gz`，否则用 CPU。CrispASR 的 Windows CUDA 12 预编译套件从 Pascal 起算。 | 先用 `vulkan-x64.zip`，Vulkan 不可用时用 `cpu-x64.zip`。 |

**CUDA 13.0–13.4 的驱动有机会执行 13.5 套件。** NVIDIA 将 CUDA 13.5 对应到 **R620**，并允许 **R580 起**的 13.x 驱动在一定条件下执行较新的同代程序。若程序需要新版驱动功能，或需要由旧驱动即时编译较新的 PTX，仍可能失败。RTX 50 的情况也要看 GPU 架构。CUDA 12.4 无法原生编译 Blackwell 核心，是否能靠相容 PTX 执行取决于该套件的建置方式，所以在 RTX 50 上优先选 CUDA 13.5 或 Vulkan。GTX 10 等旧卡即使显示 CUDA 13，也应沿用支援该架构的 CUDA 12 套件。

> **CrispASR CUDA。** 第一次安装选 `libcrispasr-windows-x86_64-cuda.tar.gz`、`libcrispasr-windows-x86_64-cuda126.tar.gz` 或 `crispasr-windows-x86_64-cuda13.zip` 的完整版本，内附对应的 CUDA 执行阶段 DLL。`non-cuda` 是省略这些 DLL 的精简包，适合已备妥同版配套 DLL 的用户。LiveTranslate 优先从 CrispASR 目录载入 DLL；缺少 CUDA 执行阶段 DLL 时，再搜寻 `CUDA_PATH`（含 `bin/x64`、`bin`）及 `PATH`。DLL 载入时不另行校验 CUDA 版本。
#### AMD、Intel 与纯 CPU 电脑
**一般在amd gpu外不推荐别的设备**。本项目未做低性能适配或实现，主要原因在于哪怕是目前的顶尖轻量化模型比如[TinyASR](https://huggingface.co/TelegramMessenger/TinyASR)，在官方评测中尚且自己表明错误数近乎cohere2的两倍，远远没有达到比较能看的地步

UPDATE: 好吧，[peel-listen-1](https://huggingface.co/BananaPeelLabs/peel-listen-1)似乎比较可用了，但是翻译模型目前还是比较存在问题，要是能搭配[VoxNexus-MT-0.6B](https://huggingface.co/voxnexusai/VoxNexus-MT-0.6B-GGUF)就好了，不过这玩意桌面端适配貌似还是依托，而且我用cpu跑的话一句一秒延迟都不少见（这还是不支持上下文纯单句翻译的情况下），所以实际还是不太行

| 常见硬件 | CrispASR 首选 | llama.cpp 首选 |
| --- | --- | --- |
| **AMD RX 6600／6700 XT／6800 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz`，使用 AMD 显示驱动 | `vulkan-x64.zip` |
| **AMD RX 7800 XT／7900 XTX／9070 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz` | 先用 `vulkan-x64.zip`。若该显卡和驱动可用 `rocm-10.0-x64.zip`，可用实际要跑的翻译模型比较延迟。 |
| **Intel Arc A750／A770／B580** | `libcrispasr-windows-x86_64-vulkan.tar.gz`，使用 Intel 显示驱动 | 先用 `vulkan-x64.zip`。Windows 11 上可比较 `sycl-x64.zip`，尤其是 Vulkan 有相容性或速度问题时。 |
| **只有新款内显**，例如 Radeon 780M／890M、Core Ultra 内置 Arc | 可先用 `libcrispasr-windows-x86_64-vulkan.tar.gz`。共享内存吃紧时，让 ASR 使用 CPU。 | 先用 `vulkan-x64.zip` 搭配较小的翻译模型。若内显推理延迟较高，改用 `cpu-x64.zip`。 |
| **旧 Intel UHD、无可用 GPU，或只想用 CPU** | 有 AVX2、FMA 的 CPU 用 `libcrispasr-windows-x86_64.tar.gz`。旧 CPU 选 `libcrispasr-windows-x86_64-cpu-legacy.tar.gz`。 | `cpu-x64.zip` |

对 AMD 和 Intel，**Vulkan 是容易部署的起点**。ROCm 与 SYCL 的表现会随驱动、模型和量化而变。若要比较，使用同一个 GGUF，测 LiveTranslate 实际翻译短句的延迟。Intel 的 `openvino-2026.5-x64.zip` 默认使用 CPU，有确认目标模型与 GPU／NPU 相容后再选。
### 自编译CrispASR
为什么有必要：

CrispASR在发布新模型支持或者较重大bug修复之后不会立刻发新release。实际上，在本项目做完haas-ja-v1.5与双vad配置之后，CrispASR还没推出相关功能的release v0.8.62，因此现在项目内置的CrispASR下载只能下的旧版release，**是没办法使用本项目目前的基础功能比如vad的**。

官方编译教学见：
https://github.com/CrispStrobe/CrispASR/blob/main/docs/install.md#windows-convenience-scripts

我做了两个更完善的编译bat：
[check-environment.bat](docs\check-environment.bat)、[build-crispasr.bat](docs\build-crispasr.bat)

- git clone 的 [CrispASR](https://github.com/CrispStrobe/CrispASR) 或者你的fork 到任意一个地方，将两个bat放在CrispASR文件夹同目录
- 运行check-environment.bat解决环境问题
- 运行build-crispasr.bat
  - rtx50: `build-crispasr.bat rtx50 -j 16`
  - 通用cuda: `build-crispasr.bat cuda -j 16`
  - vulkan: `build-crispasr.bat vulkan -j 16`
  - `-j `为平行编译数，cpu顶不住就调低
## OBS 与 YouTubeLiveChatFlusher

- **OBS。** 在**设定 → 字幕**启用 OBS 字幕并套用设定。在 OBS 新增**浏览器来源**，贴上 LiveTranslate 显示的本机网址（默认 `http://127.0.0.1:8765/`），来源尺寸可先设成 **1920 × 300**。把字幕来源放在视频来源上方。隐藏桌面字幕窗口时，OBS 字幕仍可独立运作。
- **YouTubeLiveChatFlusher。** 启动内置本机翻译模型后，到**设定 → 翻译**复制完整的 Chat Completions 网址。在 Flusher 选择 **POST**、**OpenAI-compatible API** 与 **OpenAI** 回应格式，贴上网址并用 `flusher` 作为 API 密钥。若工具要求模型 ID，就填入已选用的模型。在 LiveTranslate 设定翻译语言。其他 OpenAI 相容工具可使用以 `/v1` 结尾的基础网址，以及 `GET /v1/models` 列出的模型 ID。Hy-MT3 的网关连接端口可能在重启后变动，届时请重新复制网址。[详细设定](docs/INSTALLATION.md)
  - **接入YouTubeLiveChatFlusher或者外部翻译项目、工具的话，建议将`--parallel`设为4并将相应`—ctx-size`与`-n-predict`大概翻四倍**

## 模型测评与 benchmark

项目报告涵盖 **PLaMo 3 Translate 2B 与 Hy-MT3 1.8B 对比**、**历史上下文的格式**，以及使用 **0、3、6 或 8 段历史原文**的差异。在项目的日语直播转繁体中文测试中，PLaMo 3 2B 的译文较稳定。若用 PLaMo 翻译同类内容，可从前 3 段原文开始。[Benchmark 索引](docs/benchmark/README.md) 

## 参数设定
除非你知道自己在做什么，不要更改Periodic 模式下的最短静音
| 参数 | 用途 |
| --- | --- |
| VAD 正／负阈值 | 达到正阈值时进入语音状态，低于负阈值时开始检查是否结束。默认分别为 0.50／0.35。 |
| 最短语音／最短静音 | 过滤短暂声响，并在静音持续足够时间后确认语音结束。默认最短语音 320 ms，Periodic 模式最短静音 1000 ms，依静音结束分段的模式为 250 ms。 |
| Periodic ASR／间隔／Max speech | 新一轮语音开始后 2 秒首次检查，之后按设定间隔检查（默认 2000 ms）。Max speech 限制目前窗口长度，Periodic 模式默认 10 秒，依静音结束分段的模式为 5 秒。 |
| 依语言指定 ASR 模型 | 日语默认选用 Haas-ja v1.5。其他语言与自动辨识使用指定的多语模型。Cohere Nano 的模型档较小。 |
| Context size／Max generation／Parallel | 分别控制 llama.cpp 的上下文预算、每次请求的最大生成 token 数及服务器并行槽位。本机默认 768 tokens、384 tokens、1 个槽位。 |
| Port／Cache RAM／Timeout | 设定本机连接端口、供 llama.cpp 提示词缓存使用的主存上限，以及翻译请求等待时间。PLaMo 网关默认为 9999。Hy-MT3 的设定值用于推理服务器，网关另用一个连接端口。 |
| 历史原文／词汇表／提示词／采样 | 控制前文、用语、翻译指令及输出变化程度。内置本机翻译默认使用前 3 段原文（[评测见](docs\benchmark\plamo_history_values.en.md)）。可用选项取决于后端和模型。 |
| 字幕图层与样式 | 选择原文和译文图层、附加目标语言、字体、版面、显示时间与 OBS 输出。 |

完整栏位、默认值与可调范围请见[参数设定参考](docs/SETTINGS.md)。

## 技术文件

- [架构与程序流程](docs/ARCHITECTURE.md)说明音讯撷取、原生推论、Periodic 分段、翻译路由、设定套用及字幕同步。
- [安装与整合](docs/INSTALLATION.md)说明执行套件选择、从源代码启动、翻译网关，以及 Flusher 和 OBS 的设定方式。
- [参数设定参考](docs/SETTINGS.md)逐项说明 VAD、ASR、本机模型、API、词汇表及显示选项。

## 致谢


- [CrispASR](https://github.com/CrispStrobe/CrispASR) 提供原生辨识和 VAD。项目使用 [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF)、[Haas-ja](https://huggingface.co/cstr/Haas-ja-v1.5-GGUF)、[Silero VAD](https://github.com/snakers4/silero-vad) 及 [Euphon VAD-R](https://huggingface.co/tetiai/euphon-vad-r-GGUF)。
- [llama.cpp](https://github.com/ggml-org/llama.cpp) 执行 [Preferred Networks 的 PLaMo 3 Translate](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) 与 [Tencent Hunyuan 的 Hy-MT3](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF)。
- 桌面界面使用 [Tauri](https://tauri.app/) 和 [Vue](https://vuejs.org/)。音讯使用 [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) 及参考 [SpeexDSP](https://github.com/xiph/speexdsp) 实作的重采样器。字幕与文字翻译分别可整合 [OBS Studio](https://obsproject.com/) 和 [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher)。

## 授权

LiveTranslate 采用 [BSD 3-Clause License](LICENSE)。第三方执行环境、函数库与模型权重适用[各自的授权](THIRD-PARTY-NOTICES.txt)。
