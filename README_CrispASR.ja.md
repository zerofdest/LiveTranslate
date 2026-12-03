[English](README_CrispASR.en.md) | **日本語** | [繁體中文](README_CrispASR.zh_hant.md) | [简体中文](README_CrispASR.zh_hans.md)

[CrispASR](https://github.com/CrispStrobe/CrispASR)
One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.
## 機能概要

CrispASR の Realtime WebSocket API を通じて、LiveTranslate がキャプチャした音声を ASR モデルに渡して音声認識を行い、発話の開始・終了の検出および無音区間による分割はすべて FireRedVAD に任せます。

- 理論上、CrispASR が対応する 148 のバックエンドの全モデルと連携可能
- torch はもういらない。モデルを除いた依存関係のダウンロード容量は 1 GB 未満（CrispASR を含む）
- 無音区間による分割は CrispASR の FireRedVAD が担当し、LiveTranslate 内蔵の VAD、無音区間による分割、yasbd-lib、信頼度（Confidence）に基づく判定は使用しません。
- 非ストリーミング認識（commit-only）のみ対応。LiveTranslate は最終認識結果のみを処理し、逐次的な ASR や暫定字幕のプレビューは行いません。
- モデルの重みの読み込みで数秒間待たされることなく、即座に起動

## インストールと設定

### インストール
#### LiveTranslate の依存関係
`install.bat` を実行し、`2` を選択します。

```text
[1] Normal (all ASR engines)
[2] CrispASR (client dependencies only)
```

#### CrispASR
- [CrispASR](https://github.com/CrispStrobe/CrispASR/releases/latest) をダウンロード
- 使用したいモデルの CrispASR 対応 GGUF もダウンロード（大半は [CrispStrobe](https://huggingface.co/cstr) が公開しています）
    - 例：現時点で最も優れた日本語 ASR モデル [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF/tree/main)
    - 英語および欧州言語向け ASR [fluid-speech-pro](https://huggingface.co/cstr/fluid-speech-pro-GGUF/tree/main)

起動コマンドの例：\
cmd:
```cmd
"I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
または\
powershell:
```powershell
& "I:\Subtitle Edit\CrispASR\crispasr.exe" --server --backend haas -m "I:\Subtitle Edit\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "I:\Subtitle Edit\CrispASR\models\firered-vad.gguf" -vsd 300 --port 8080 --ws-port 8081
```
`-vsd`（VAD minimum silence duration）は、FireRedVAD が発話終了と判定するまでに必要な最小無音時間を調整するパラメータです。単位はミリ秒（ms）です。

推奨設定：`-vsd 300`（300 ms）。

### LiveTranslate の起動と翻訳 API の設定
ローカル実行におすすめの翻訳モデル：\
[plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf)\
[Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf)

個人的に [flores_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus) を使って、両モデルの英語から中国語への翻訳性能を軽く比較してみました。\
使用したのは [eng_Latn](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/eng_Latn.jsonl) と [cmn_Hant](https://huggingface.co/datasets/openlanguagedata/flores_plus/blob/main/devtest/cmn_Hant.jsonl) です。\
簡体字中国語はテストしていません。

| 評価指標 | Hy-MT | PLaMo-3 | スコア差（絶対値） | 相対改善率 |
| --- | --- | --- | --- | --- |
| chrF | 30.7367 | **33.0685** | +2.3318 | +7.59% |
| chrF++ | 23.7840 | **28.1629** | +4.3789 | +18.41% |
| BLEU_zh | 34.5848 | **37.4151** | +2.8303 | +8.18% |

| 評価指標 | Hy-MT | PLaMo-3 | レイテンシ削減率 |
| --- | --- | --- | --- |
| 平均レイテンシ | 160.441 ms | **134.733 ms** | 16.02% |
| 中央値レイテンシ | 153.354 ms | **127.550 ms** | 16.83% |
| P95 レイテンシ | 244.928 ms | **204.816 ms** | 16.38% |

結果として、翻訳品質、推論速度、文単位の比較のいずれでも PLaMo が HY を上回りました。ただし、そこまで厳密に検証したわけではないので、参考程度にしてください。\
日本語から中国語への翻訳なら、なおさら迷う必要はないと思います。\
ただし、PLaMo は対応言語が少なく、欧州言語への対応も比較的弱いです。
### CrispASR の接続設定
デフォルト設定は以下のとおりです。
| 項目 | 設定値 |
| --- | --- |
| Engine | `CrispASR` |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |

> 注意：この連携では CrispASR の Realtime WebSocket API を使用します。そのポート番号は `--ws-port` で指定したポート番号に 1 を加えた値です。そのため、上記の起動コマンドで `--ws-port 8081` を指定した場合、LiveTranslate では `8081` ではなく `8082` を設定してください。

### Max speech（LiveTranslate）

`Settings → VAD / ASR → Timing → Max speech` から調整できます。
- デフォルト値：`8.0 s`
- 調整範囲：`2.0–30.0 s`
- 実行中にリアルタイムで調整可能。LiveTranslate や CrispASR の再起動は不要です。

FireRedVAD が発話開始を通知すると、LiveTranslate は送信済みの音声の長さから連続発話時間を算出します。FireRedVAD が先に発話終了を検出した場合は、CrispASR が自然な区切りで音声を分割します。発話が続いて `Max speech` に達した場合は、LiveTranslate が自発的に commit を送信し、CrispASR に現在の音声区間の認識を要求します。

### ソース言語
注意：このモードでは、オーバーレイで選択したソース言語は ASR モデルには渡されません。ASR の認識言語はモデルによる自動検出、または CrispASR の起動引数によって決まります。ソース言語は翻訳モデルにのみ渡されます。

### ワンクリック起動の例
`start.bat` の先頭に以下を追加します。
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
起動パスと引数は、自分の環境や用途に合わせて変更してください。

最後にファイル名を変更して同じディレクトリに保存します。特定の言語の ASR を使いたいときは、対応する `.bat` ファイルを実行するだけです。

ファイル名の先頭に `_` などの記号を付けておけば、エクスプローラーで上の方に表示され、擬似的にピン留めすることもできます。

例：[_start.eu](_start.eu.bat) | [_start.ja](_start.ja.bat)
