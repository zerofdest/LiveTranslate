# LiveTranslate
> [CrispASR](https://github.com/CrispStrobe/CrispASR) branch  
> **One C++ binary, 154 backends — 73 of them TTS engines — plus multilingual text translation, zero Python dependencies.**

**English** · [繁體中文](README.zh_hant.md) · [简体中文](README.zh.md) · [日本語](README.ja.md)

Real-time translated subtitles for Windows system audio or microphone input.

## Key features
- **3-second startup, including all models and the UI.**
- **Lightweight Vue 3 + Tauri 2 WebUI, just 23 MB (ZIP).**
- **State-of-the-art models for local speech recognition and translation.**
  - CrispASR provides the built-in VAD and ASR models, with more than 40 additional backends that could be integrated.
  - Voice activity detection averages the streaming output of Silero VAD 6.3 and Euphon VAD-R. Cohere 2 handles multilingual recognition, and Haas-ja v1.5 is specialized for Japanese.
  - The built-in launcher uses llama.cpp to run translation models. PLaMo 3 Translate 2B handles translation between major languages, and Hy-MT3 1.8B extends coverage to less widely supported languages.
  - Start a translation model with one click and use its OpenAI-compatible API with most external translation tools. [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher) integration lets you translate existing live chat messages directly.
- **Periodic segmentation works through continuous speech.** Periodic mode preserves recognition accuracy and keeps captions segmented and on pace even when several people speak continuously and there are no silent gaps.
- **Microphone input and OBS livestreaming support.**

## Supported languages

LiveTranslate has separate language menus for speech recognition and translation.

| Model | Languages available in LiveTranslate |
| --- | --- |
| **Cohere Transcribe 2 / 2 Nano** · 14 recognition languages | Japanese `ja`, English `en`, Chinese `zh`, Korean `ko`, French `fr`, German `de`, Spanish `es`, Portuguese `pt`, Italian `it`, Dutch `nl`, Polish `pl`, Greek `el`, Arabic `ar`, Vietnamese `vi`. Automatic detection `auto` is also available. |
| **Haas-ja v1.5** · 1 recognition language | Japanese `ja`. |
| **PLaMo 3 Translate** · 15 translation targets | Japanese `ja`, English `en`, Simplified Chinese `zh-hans`, Traditional Chinese `zh-hant`, Korean `ko`, Arabic `ar`, German `de`, Spanish `es`, French `fr`, Indonesian `id`, Italian `it`, Dutch `nl`, Russian `ru`, Thai `th`, Vietnamese `vi`. |
| **Hy-MT3** · 33 translation targets | Simplified Chinese `zh-hans`, Traditional Chinese `zh-hant`, English `en`, Japanese `ja`, Korean `ko`, French `fr`, German `de`, Italian `it`, Spanish `es`, Portuguese `pt`, Russian `ru`, Polish `pl`, Czech `cs`, Dutch `nl`, Ukrainian `uk`, Arabic `ar`, Persian `fa`, Turkish `tr`, Hebrew `he`, Hindi `hi`, Bengali `bn`, Urdu `ur`, Gujarati `gu`, Tamil `ta`, Telugu `te`, Marathi `mr`, Vietnamese `vi`, Thai `th`, Malay `ms`, Indonesian `id`, Filipino `tl`, Khmer `km`, Burmese `my`. |

- **Speech recognition.** Cohere performs less well on Mandarin, Greek, Arabic, and Dutch. Haas-ja v1.5 performs particularly well on Japanese.
- **PLaMo 3 Translate.** The built-in menu includes the better-performing languages. Translation between Chinese, Japanese, and English works well. Translation involving Russian is relatively weaker.
- **Hy-MT3.** Translation involving Tamil `ta`, Marathi `mr`, Urdu `ur`, Burmese `my`, Khmer `km`, and Telugu `te` is relatively weaker.

## Quick start

1. Download `Livetranslate-Windows-x64.zip` from [Releases](https://github.com/zerofdest/LiveTranslate/releases), extract it, and run `LiveTranslate.exe`. To run the project from source, see [Run from source](docs/INSTALLATION.md#run-from-source).
2. Quick Setup downloads runtimes and models for a single mainstream consumer GPU, such as an NVIDIA RTX 20 series or newer, or an AMD Radeon discrete GPU. Choose Custom for multiple GPUs or drivers, integrated graphics, manual performance tuning, or other complex setups. After GPU detection, choose Japanese or multilingual speech recognition and click **Download**.
   Choose how many files to download at once (default 4). Quick Setup checks the default folders, then `CRISPASR_PATH`, `LLAMA_CPP_PATH` or `LLAMA_PATH`, then `PATH`. It reuses each compatible engine independently. A new CUDA installation of llama.cpp always includes the matching `cudart` archive immediately after the llama.cpp ZIP in the queue.
3. For custom setup, open **Settings → VAD / ASR** and specify the CrispASR directory, the shared Model Path for the ASR and both VAD model files, and the ASR model. Use the Download buttons next to each model to install it. Then select your playback device, microphone, or both.
4. To configure local translation manually, go to **Settings → Translation**, select **llama.cpp Local**, and specify the llama.cpp and GGUF model directories. For an existing translation service, select **OpenAI-compatible API** and enter the API base URL, model ID, and any API key the service requires. Select the source and target languages, click **Confirm**, and play audio or speak into the microphone to check the captions.

## Custom

### Choosing Windows x64 packages

**Check your GPU model first, then your driver version. You can choose a different backend for CrispASR and llama.cpp.** The CrispASR `crispasr-windows-x86_64-cuda13.zip` package uses CUDA 13.0. The llama.cpp b13368 CUDA 13 package uses CUDA 13.5. NVIDIA users can run `nvidia-smi` to check the GPU model and the `CUDA Version` field (shown as `CUDA UMD Version` in newer releases). This field reports the CUDA version supported by the driver.

The tables show filename suffixes. CrispASR Windows x64 ZIPs begin with `crispasr-windows-x86_64-`, and llama.cpp ZIPs begin with `llama-b13368-bin-win-`. Use CrispASR v0.8.62 or later to run Haas-ja v1.5 and average the outputs of Silero VAD 6.3 and Euphon VAD-R.

#### NVIDIA GPUs

**Generally, updating your driver is recommended if its supported CUDA version is below 13.0. There are three reasons: it is a newer version, the cu13 release packages are significantly smaller, and CrispASR's&#x20;**`cuda13.zip`**&#x20;includes both the CLI and LIB, eliminating the need to download them separately as with other packages.**

| GPU and driver | Recommended CrispASR package | Recommended llama.cpp package |
| --- | --- | --- |
| **RTX 50 series** such as the 5060, 5070 Ti, or 5090, with driver support for **CUDA 13.5 or later** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip` |
| **RTX 50 series** with driver support for **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | Start with `vulkan-x64.zip` if you cannot update the driver. To use CUDA, you can test whether the 13.5 package runs with minor-version compatibility. |
| **RTX 50 series** with driver support for **CUDA 12.8–12.9** | `libcrispasr-windows-x86_64-cuda.tar.gz`, which includes CUDA 12.8 and supports Blackwell | `vulkan-x64.zip`. Use the CUDA 13.5 package after updating to a driver that supports CUDA 13.5. |
| **GTX 16 / RTX 20, 30, and 40 series** with driver support for **CUDA 13.5 or later** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip`. If CUDA 12.4 is already working reliably, you can keep using it. |
| **Same series** with driver support for **CUDA 13.0–13.4** | `crispasr-windows-x86_64-cuda13.zip` | `cuda-12.4-x64.zip` is a reliable starting point. To use 13.5, test it with your current driver. |
| **Same series** with driver support for **CUDA 12.x** | Use `libcrispasr-windows-x86_64-cuda.tar.gz` for **12.8 or later** and `libcrispasr-windows-x86_64-cuda126.tar.gz` for **12.6 to below 12.8**. For **12.4–12.5**, start with `libcrispasr-windows-x86_64-vulkan.tar.gz` if you cannot update the driver. | Use `cuda-12.4-x64.zip` if the driver supports **12.4 or later**. For an older driver you cannot update, start with `vulkan-x64.zip`. |
| **GTX 10 series (Pascal) or TITAN V (Volta)** | Use `libcrispasr-windows-x86_64-cuda.tar.gz` if the driver supports **12.8 or later** and `libcrispasr-windows-x86_64-cuda126.tar.gz` for **12.6 to below 12.8**. Try Vulkan first with older drivers. | Use `cuda-12.4-x64.zip` and confirm that inference completes on the GPU. Switch to `vulkan-x64.zip` if it fails. |
| **Maxwell GPUs** such as the GTX 750 Ti or GTX 960 | Use `libcrispasr-windows-x86_64-vulkan.tar.gz` if the graphics driver supports Vulkan compute, or use the CPU package otherwise. CrispASR's prebuilt Windows CUDA 12 packages target Pascal and newer GPUs. | Start with `vulkan-x64.zip`. Use `cpu-x64.zip` if Vulkan is unavailable. |

**Drivers that report CUDA 13.0–13.4 may be able to run the 13.5 package.** NVIDIA pairs CUDA 13.5 with **R620** and allows 13.x drivers starting at **R580** to run applications built with newer 13.x toolkits under certain conditions. An application can still fail if it requires a newer driver feature or if the older driver has to compile newer PTX at runtime. GPU architecture is another factor for the RTX 50 series. CUDA 12.4 cannot compile native Blackwell kernels, and whether compatible PTX can run depends on how the package was built. Use CUDA 13.5 or Vulkan first on RTX 50 GPUs. Older GPUs such as the GTX 10 series should use a CUDA 12 package that supports their architecture, even if the driver reports CUDA 13.

> **CrispASR CUDA.** For a first-time installation, choose the full `libcrispasr-windows-x86_64-cuda.tar.gz`, `libcrispasr-windows-x86_64-cuda126.tar.gz`, or `crispasr-windows-x86_64-cuda13.zip` package, which includes the corresponding CUDA runtime DLLs. The smaller `-non-cuda` packages omit these DLLs and are suitable if you already have the matching DLLs. CUDA 12.6 and 12.8 use the same DLL filenames. Use the DLLs that match your package version. LiveTranslate first loads from the CrispASR directory. For missing CUDA runtime DLLs, it also searches `CUDA_PATH` (including `bin/x64` and `bin`) and then `PATH`. No separate CUDA version validation is performed during DLL loading.

#### AMD, Intel, and CPU-only computers
**In general, hardware other than AMD GPUs is not recommended among these options.** This project does not implement optimizations or adaptations for low-performance hardware. The main reason is that even leading lightweight models such as [TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) report nearly twice as many errors as Cohere2 in their own official benchmarks, falling well short of a reasonably acceptable level of accuracy.


UPDATE: Well, [peel-listen-1](https://huggingface.co/BananaPeelLabs/peel-listen-1) seems much more usable now, but the translation model still has considerable issues. It would be nice to pair it with [VoxNexus-MT-0.6B](https://huggingface.co/voxnexusai/VoxNexus-MT-0.6B-GGUF), but desktop support still seems pretty rough. When I run it on my CPU, a latency of around one second per sentence is not uncommon (and that's with single-sentence translation without any context support). So it's still not particularly viable in practice.
| Common hardware | Recommended CrispASR package | Recommended llama.cpp package |
| --- | --- | --- |
| **AMD RX 6600 / 6700 XT / 6800 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz` with the AMD graphics driver | `vulkan-x64.zip` |
| **AMD RX 7800 XT / 7900 XTX / 9070 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz` | Start with `vulkan-x64.zip`. If your GPU and driver can run `rocm-10.0-x64.zip`, compare latency using the translation model you plan to run. |
| **Intel Arc A750 / A770 / B580** | `libcrispasr-windows-x86_64-vulkan.tar.gz` with the Intel graphics driver | Start with `vulkan-x64.zip`. On Windows 11, compare with `sycl-x64.zip`, especially if you run into Vulkan compatibility or performance issues. |
| **Recent integrated GPUs**, such as Radeon 780M / 890M or integrated Arc on Core Ultra | Start with `libcrispasr-windows-x86_64-vulkan.tar.gz`. Run ASR on the CPU if shared memory is limited. | Start with `vulkan-x64.zip` and a smaller translation model. Use `cpu-x64.zip` if inference is slower on the integrated GPU. |
| **Older Intel UHD, no usable GPU, or CPU-only preference** | Use `libcrispasr-windows-x86_64.tar.gz` for CPUs with AVX2 and FMA, and `libcrispasr-windows-x86_64-cpu-legacy.tar.gz` for older CPUs. | `cpu-x64.zip` |

For AMD and Intel, **Vulkan is an easy starting point**. ROCm and SYCL performance varies by driver, model, and quantization. To compare them, use the same GGUF model and measure how long LiveTranslate takes to translate short sentences. Intel's `openvino-2026.5-x64.zip` uses the CPU by default. Choose it after confirming that your target model works with the GPU or NPU.
### Building CrispASR from Source

Why this is necessary:

CrispASR does not immediately publish a new release after adding support for new models or fixing major bugs. In fact, by the time this project had completed the integration of Haas-ja-v1.5 and dual-VAD configuration, CrispASR had yet to publish release v0.8.62 containing the relevant features. As a result, the built-in CrispASR downloader can currently only download an older release, **which does not support some of this project's core features, such as VAD.**

Official build instructions:
https://github.com/CrispStrobe/CrispASR/blob/main/docs/install.md#windows-convenience-scripts

I've created two improved batch scripts for building CrispASR:
[check-environment.bat](docs/check-environment.bat) and [build-crispasr.bat](docs/build-crispasr.bat).

- Clone [CrispASR](https://github.com/CrispStrobe/CrispASR) or your fork to any location, and place both batch scripts alongside the CrispASR directory (not inside it).
- Run `check-environment.bat` to resolve any build environment issues.
- Run `build-crispasr.bat` with the appropriate build target:
  - RTX 50 series: `build-crispasr.bat rtx50 -j 16`
  - General CUDA: `build-crispasr.bat cuda -j 16`
  - Vulkan: `build-crispasr.bat vulkan -j 16`
  - `-j` specifies the number of parallel build jobs. Reduce this value if your CPU cannot handle the workload.
## OBS and YouTubeLiveChatFlusher

- **OBS.** Enable OBS captions under **Settings → Captions** and apply the settings. Add a **Browser Source** in OBS and paste the local URL shown by LiveTranslate (default `http://127.0.0.1:8765/`). Start with a source size of **1920 × 300** and place the caption source above the video source. OBS captions keep running when the desktop caption window is hidden.
- **YouTubeLiveChatFlusher.** Start the built-in local translation model and copy the full Chat Completions URL from **Settings → Translation**. In Flusher, select **POST**, **OpenAI-compatible API**, and the **OpenAI** response format. Paste the URL and use `flusher` as the API key. If Flusher asks for a model ID, enter the one for your selected model. Set the translation languages in LiveTranslate. Other OpenAI-compatible tools can use the base URL ending in `/v1` and a model ID returned by `GET /v1/models`. The Hy-MT3 gateway port may change after a restart. If it changes, copy the URL again. [Setup details](docs/INSTALLATION.md)
- **When integrating YouTubeLiveChatFlusher or other external translation projects or tools, it is recommended to set `--parallel` to 4 and increase both `--ctx-size` and `-n-predict` to approximately four times their original values.**

## Model comparisons and benchmarks

The project reports **compare PLaMo 3 Translate 2B with Hy-MT3 1.8B**, examine the **history context format**, and compare using **0, 3, 6, or 8 previous source segments**. PLaMo 3 2B produced more consistent translations in the project's Japanese livestream-to-Traditional-Chinese tests. If you use PLaMo for similar content, start with the previous three source segments. [Benchmark index](docs/benchmark/README.md)

## Settings

Keep the default minimum silence in Periodic mode unless you know how the change will affect segmentation.

| Setting | Purpose |
| --- | --- |
| VAD positive and negative thresholds | Speech starts when the positive threshold is reached. Once the score falls below the negative threshold, the VAD starts checking for the end of speech. The defaults are 0.50 and 0.35 respectively. |
| Minimum speech and minimum silence | Filter out brief sounds and confirm the end of speech after enough silence. Minimum speech defaults to 320 ms. Minimum silence defaults to 1000 ms in Periodic mode and 250 ms in modes that split on silence. |
| Periodic ASR / Interval / Max speech | The first check runs 2 seconds after speech starts, followed by checks at the configured interval (default 2000 ms). Max speech caps the current window at 10 seconds by default in Periodic mode and 5 seconds in modes that split on silence. |
| ASR model by language | Japanese uses Haas-ja v1.5 by default. Other languages and automatic detection use the selected multilingual model. Cohere Nano has a smaller model file. |
| Context size / Max generation / Parallel | Set the llama.cpp context budget, the maximum number of tokens generated per request, and the number of server slots. The local defaults are 768 tokens, 384 tokens, and 1 slot. |
| Port / Cache RAM / Timeout | Set the local port, the RAM limit for the llama.cpp prompt cache, and how long a translation request can wait. The PLaMo gateway defaults to port 9999. For Hy-MT3, the configured port is used by the inference server, and the gateway uses a separate port. |
| Source history / Glossary / Prompt / Sampling | Control the preceding text, terminology, translation instructions, and output variation. Built-in local translation uses the previous three source segments by default ([benchmark](docs/benchmark/plamo_history_values.en.md)). Available options depend on the backend and model. |
| Caption layers and styling | Choose source and translation layers, additional target languages, fonts, layout, display duration, and OBS output. |

See the [settings reference](docs/SETTINGS.md) for all fields, default values, and valid ranges.

## Technical documentation

- [Architecture and program flow](docs/ARCHITECTURE.md) covers audio capture, native inference, Periodic segmentation, translation routing, applying settings, and caption synchronization.
- [Installation and integration](docs/INSTALLATION.md) covers choosing runtime packages, running from source, the translation gateway, and setting up Flusher and OBS.
- [Settings reference](docs/SETTINGS.md) covers the VAD, ASR, local model, API, glossary, and display options.

## Acknowledgments

- [CrispASR](https://github.com/CrispStrobe/CrispASR) provides native speech recognition and VAD. The project uses [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF), [Haas-ja](https://huggingface.co/cstr/Haas-ja-v1.5-GGUF), [Silero VAD](https://github.com/snakers4/silero-vad), and [Euphon VAD-R](https://huggingface.co/tetiai/euphon-vad-r-GGUF).
- [llama.cpp](https://github.com/ggml-org/llama.cpp) runs [PLaMo 3 Translate from Preferred Networks](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) and [Hy-MT3 from Tencent Hunyuan](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF).
- The desktop interface uses [Tauri](https://tauri.app/) and [Vue](https://vuejs.org/). Audio uses [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) and a resampler based on [SpeexDSP](https://github.com/xiph/speexdsp). Captions integrate with [OBS Studio](https://obsproject.com/), and text translation integrates with [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher).

## License

LiveTranslate is licensed under the [BSD 3-Clause License](LICENSE). Third-party runtimes, libraries, and model weights are covered by [their respective licenses](THIRD-PARTY-NOTICES.txt).
