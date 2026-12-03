[English](README_CrispASR.en.md) | [日本語](README_CrispASR.ja.md) | [繁體中文](README_CrispASR.zh_hant.md) | **简体中文**

[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
## 功能简述

透过 CrispASR 的 Realtime WebSocket API，将 LiveTranslate 撷取的音讯交由 ASR model进行语音辨识，并完全使用 FireRedVAD 判断语音起止及静音断句。

- 理论上支援接入 CrispASR 支持的148 backends下的所有模型
- torch 滚出我的世界。模型外requirements下载大小小于1G（包括CrispASR）
- 静音断句由 CrispASR 的 FireRedVAD 负责，不使用 LiveTranslate 内置的 VAD、静音断句、yasbd-lib及信心度（Confidence）判断。
- 只做了非串流辨识（commit-only）的支持，LiveTranslate 仅处理最终辨识结果，不进行增量 ASR 或临时字幕预览。
- 无需载入权重被硬控数秒，秒启动

## 安装与配置

### 安装
#### Livetranslate 依赖
`install.bat`，选`2`：

```text
[1] Normal (all ASR engines)
[2] CrispASR (client dependencies only)
```

#### CrispASR
- 下载[CrispASR](https://github.com/CrispStrobe/CrispASR/releases/latest)
- 与你想要用的模型的CrispASR版GGUF（绝大多数来自[CrispStrobe](https://huggingface.co/cstr)）
    - 如目前日语最强ASR [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF/tree/main)
    - 英语及欧洲语言ASR [fluid-speech-pro](https://huggingface.co/cstr/fluid-speech-pro-GGUF/tree/main)

启动命令示例：\
cmd:
```cmd
"I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
或者\
powershell:
```powershell
& "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
`-vsd`（VAD minimum silence duration）用于调整 FireRedVAD 判定语音结束所需的最短静音时间，单位为毫秒（ms）。

推荐设定：`-vsd 300`（300 ms）。

### 启动 LiveTranslate 并配置翻译 API
本地部署的翻译模型推荐\
[plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf)\
[Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)

我个人有使用[flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus)稍微测试过两者的英译中水平\
使用的是[eng_Latn](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/eng_Latn.jsonl)与[cmn_Hant](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/cmn_Hant.jsonl)\
没测简中

| 评测指标    | Hy-MT   | PLaMo-3     | 绝对分差    | 相对提升    |
| ------- | ------- | ----------- | ------- | ------- |
| chrF    | 30.7367 | **33.0685** | +2.3318 | +7.59%  |
| chrF++  | 23.7840 | **28.1629** | +4.3789 | +18.41% |
| BLEU_zh | 34.5848 | **37.4151** | +2.8303 | +8.18%  |

| 评测指标   | Hy-MT      | PLaMo-3        | 延迟降低   |
| ------ | ---------- | -------------- | ------ |
| 平均延迟   | 160.441 ms | **134.733 ms** | 16.02% |
| 中位数延迟  | 153.354 ms | **127.550 ms** | 16.83% |
| P95 延迟 | 244.928 ms | **204.816 ms** | 16.38% |

结果是PLaMo 在翻译质量、推理速度以及逐句比较上均优于 HY。不过没搞太严谨和认真，参考一下就好\
日译中就更没悬念了\
但是PLaMo支持语言较少而且欧洲语言支持较差
### 配置 CrispASR 连线
默认设定如下：
| 栏位 | 设定值 |
| --- | --- |
| Engine | `CrispASR` |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |

> 注意：此接入使用的是 CrispASR 的 Realtime WebSocket API，其连接埠为 `--ws-port` 指定的连接埠加 1。因此，上述启动命令使用 `--ws-port 8081`，LiveTranslate 中应填写 `8082`，而不是`8081`。

### Max speech（LiveTranslate）

在 `Settings → VAD / ASR → Timing → Max speech` 中调整：
- 默认值：`8.0 s`
- 可调范围：`2.0–30.0 s`
- 支援运行期间即时调整，无须重新启动 LiveTranslate 或 CrispASR。

当 FireRedVAD 回报语音开始后，LiveTranslate 依已传送的音讯长度计算连续语音时长。若 FireRedVAD 先判定语音结束，则由 CrispASR 自然断句；若持续说话并达到 `Max speech`，LiveTranslate 会主动发送 commit，要求 CrispASR 辨识目前的音讯片段

### 来源语言
注意，此模式下overlay里的源語言不会传入asr模型，而是交由asr模型自动识别或是由crispasr的启动参数决定。源語言只会传入翻译模型

### 一键启动示例
在start.bat开头加上：
```bat
@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
set "PATH=%LOCALAPPDATA%\Microsoft\WinGet\Links;%PATH%"

if /i "%~1"=="--livetranslate-tab" goto livetranslate

rem Launch both Python services, then LiveTranslate, in three tabs of one window.
wt.exe -w new ^
    new-tab -d "I:\_models\scripts" --title "plamo-3-translate-2b" --suppressApplicationTitle cmd.exe /k py -3.12 "I:\_models\scripts\plamo_bridge.py" ; ^
    new-tab -d "I:\Subtitle Edit\CrispASR" --title "Haas ASR" --suppressApplicationTitle "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081 ; ^
    new-tab -d "%~dp0." --title "LiveTranslate" --suppressApplicationTitle cmd.exe /k call "%~f0" --livetranslate-tab
exit /b %errorlevel%
```
其中启动路径与参数改为自己想要的

最后改名另存为到同目录，需要特定语言的asr时直接启动对应.bat

还可以在文件名开头加上`_`等符号在文件管理器里伪置顶

示例 [_start.eu](_start.eu.bat) | [_start.ja](_start.ja.bat)