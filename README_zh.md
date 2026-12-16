# LiveTranslate

[English](README.md) | **中文**

Windows 实时音频翻译工具。捕获系统音频（WASAPI loopback）和可选的麦克风输入，语音识别后调用 LLM API 翻译，结果显示在透明悬浮字幕窗口上。

适用于看外语视频、直播、语音对话等场景——无需修改播放器，全局音频捕获即开即用。

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![Windows](https://img.shields.io/badge/Platform-Windows-0078d4)
![License](https://img.shields.io/badge/License-MIT-green)

## 功能特性

- **实时翻译管线**：系统音频 → CrispASR → LLM 翻译 → 字幕显示
- **兼容任意 OpenAI 格式 API**：DeepSeek、Grok、Qwen、GPT、Ollama、vLLM 等
- **完整分段翻译**：仅翻译已完成的 ASR 分段，完整译文返回后一次显示
- **模型独立配置**：结构化输出(JSON)、ASR 原文历史上下文、禁用思考
- **麦克风混音**：可选将麦克风输入混合到系统音频一起识别
- **透明悬浮窗**：始终置顶、鼠标穿透、可拖拽，14 种配色主题
- **内置基准测试**：对比翻译模型速度和质量

## 快速开始

安装客户端、启动 CrispASR 服务与连接模型的步骤见 [简体中文说明](README.zh.md#快速开始)。

## 配置翻译 API

设置 → 翻译标签页：

| 参数 | 示例 |
|------|------|
| API Base | `https://api.deepseek.com/v1` |
| API Key | 你的密钥 |
| Model | `deepseek-chat` |
| 代理 | `none` / `system` / 自定义地址 |

## Star History

<a href="https://www.star-history.com/?repos=TheDeathDragon%2FLiveTranslate&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/image?repos=TheDeathDragon/LiveTranslate&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/image?repos=TheDeathDragon/LiveTranslate&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/image?repos=TheDeathDragon/LiveTranslate&type=date&legend=top-left" />
 </picture>
</a>

## 许可证

[MIT License](LICENSE)
