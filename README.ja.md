# LiveTranslate — CrispASR ブランチ

[English](README.md) | [繁體中文](README.zh_hant.md) | [简体中文](README.zh.md) | **日本語**

[CrispASR](https://github.com/CrispStrobe/CrispASR) と OpenAI 互換の翻訳 API を利用する、Windows 向けリアルタイム音声認識・字幕翻訳ツールです。

ライブ配信、動画、ゲーム、ボイスチャットなどの音声をキャプチャし、独立して動作する ASR サービスで認識した後、翻訳結果を最前面の字幕ウィンドウに表示します。プレイヤーの改造や仮想オーディオケーブルは不要です。音声認識と翻訳はどちらもローカル環境で実行できます。

![Windows](https://img.shields.io/badge/Platform-Windows-0078d4)
![Python](https://img.shields.io/badge/Python-3.10--3.12-blue)
![ASR](https://img.shields.io/badge/ASR-CrispASR-orange)
![License](https://img.shields.io/badge/License-MIT-green)

本ブランチは [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) [shiwandehongbai/LiveTranslate](https://github.com/shiwandehongbai/LiveTranslate)をベースに、軽量な CrispASR クライアントを追加したものです。従来の ASR エンジンもオプションのインストールモードとして引き続き利用できます。

CrispASR を介して、最新の [cohere-transcribe-2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) および [cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) にも直接対応しています。

## CrispASR を採用する理由

[CrispASR](https://github.com/CrispStrobe/CrispASR)

単一の C++ バイナリで 148 種類のバックエンド（うち 71 種類は TTS エンジン）と多言語テキスト翻訳に対応し、Python への依存はありません。

- **CrispASR クライアントは PyTorch 不要。** 新規インストール時には `requirements-crispasr.txt` に記載された依存パッケージのみが必要で、ダウンロード容量を大幅に削減できます。モデルを除くダウンロード容量は CrispASR 本体を含めて 1 GB 未満です。
- **独立した ASR 推論サービス。** モデルの読み込み、CPU/GPU 推論、音声区間検出（VAD）は CrispASR が担当し、LiveTranslate は音声キャプチャ、翻訳、字幕表示に専念します。メインアプリケーションはローカル ASR モデルの重みの読み込みを待つ必要がありません。
- **豊富な ASR バックエンド。** Cohere、Phonon、Whisper、Parakeet など、40 種類以上の対応する CrispASR 音声認識バックエンドを利用できます。Realtime WebSocket、Server VAD、commit-only 認識に対応するバックエンドであれば互換性があります。
- **サーバー側での音声区間分割。** FireRedVAD が発話の開始と終了を検出します。発話が続く場合は、設定可能な最大発話時間に基づいて LiveTranslate が能動的に commit を送信できます。
- **デメリット：** カスタマイズ性が高い反面、設定の手間が増えます。

## 主な機能

![LiveTranslate](screenshot/zh.png)

- Windows WASAPI loopback により既定または指定の出力デバイスから音声をキャプチャ。マイクとのミキシングやマイクのみのモードにも対応。
- カスタマイズ可能な透明字幕オーバーレイと独立した字幕ウィンドウ。原文・翻訳文の表示、最前面表示、クリック透過などに対応。
- 翻訳モデルごとの独立した設定：ストリーミング出力、履歴コンテキスト、JSON 出力、プロンプトテンプレート、プロバイダー固有の思考モード制御、高度な API パラメーター。
- タイムスタンプ付きの文字起こし（原文・翻訳文・対訳）を継続保存。履歴のエクスポートや内蔵の翻訳ベンチマークにも対応。
- 従来の ASR エンジンも選択可能：faster-whisper、FunASR（SenseVoice / Fun-ASR-Nano）、Anime-Whisper、[Remote Whisper](REMOTE_ASR.md)。
- UI は英語、簡体字中国語、繁体字中国語、日本語の 4 言語に対応。

## システム構成

```text
Windows 音声 / オプションのマイク
        │  16 kHz PCM, WebSocket
        ▼
CrispASR Realtime API
        ├─ FireRedVAD（発話開始・終了の検出）
        └─ ASR モデル（commit-only 認識）
        │  確定した認識結果
        ▼
LiveTranslate ──── OpenAI 互換翻訳 API
        │                    │
        └────────── 原文・翻訳文
                          │
                オーバーレイ / 独立字幕 / 文字起こし
```

音声を継続的にキャプチャし、Base64 エンコードされた符号付き 16-bit little-endian PCM として WebSocket 経由で送信します。確定した認識結果のイベントのみが翻訳パイプラインに渡されます。CrispASR は同一 PC 上でも、接続可能な信頼できるホスト上でも実行できます。

## 動作環境

| 項目 | 要件 |
| --- | --- |
| OS | Windows 10/11 |
| Python | 3.10–3.12。インストーラーは winget による Python 3.12 のインストールを選択肢として提供可能 |
| ASR サービス | Realtime WebSocket、Server VAD、および互換性のある commit-only ASR バックエンドに対応する CrispASR バージョン |
| モデル | 対応する ASR GGUF モデルおよび FireRedVAD モデル |
| 翻訳 | ローカルまたはリモートの OpenAI 互換 API |
| GPU | クライアント側は不要。推論用ハードウェアと実行環境は ASR・翻訳サービスに依存 |

## クイックスタート

### 1. LiveTranslate のインストール

本ブランチのソースコードを取得し、プロジェクトディレクトリで `install.bat` を実行して `2` を選択します。

```text
[1] Normal (all ASR engines)
[2] CrispASR (client dependencies only)
```

インストーラーは Python を検出し、`.venv` を作成または再利用して、軽量クライアントの依存パッケージをインストールし、インストール完了マーカーを記録します。CrispASR モードでは GPU の検出と PyTorch のインストールを省略します。ただし、CrispASR 本体とモデルは別途インストールする必要があります。

<details>
<summary>PowerShell でインストールする場合</summary>

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Mode crispasr
```

`start.bat` はインストール完了マーカーを確認するため、`pip install` のみを実行するのではなく、`install.bat` または上記のインストーラーを使用してください。

</details>

### 2. CrispASR とモデルのダウンロード

[CrispASR Releases](https://github.com/CrispStrobe/CrispASR/releases/latest) から適切な実行ファイルと対応する GGUF モデル（FireRedVAD を含む）をダウンロードしてください。変換済みモデルの多くは [CrispStrobe の Hugging Face ページ](https://huggingface.co/cstr) から入手できます。

| ASRモデル | パラメータ数 | 備考 | 遅延 |
| --- | ---: | --- | --- |
| [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF) | 0.6B | 低遅延の日本語特化型モデル。日本語認識精度はNanoを上回るが、Cohere 2Bには及ばない | 30–200ms、通常は100ms未満 |
| [Cohere Transcribe 2.0 Nano](https://huggingface.co/cstr/cohere-transcribe-2.0-nano-GGUF) | 0.5B | 低遅延の多言語ASRモデル。日本語以外の言語では最高クラスの認識精度を誇る | |
| [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF) | 2B | 現時点で中～高遅延の多言語ASRモデルの中で最高の認識精度を誇る。多言語配信において、同一文内に2つの言語が混在する場合でもシームレスに言語を切り替えられる | 100–400ms、主に100ms台～200ms台。長文では遅延が不安定 |

量子化は Q8 を優先してください。

### 3. ASR サービスの起動

以下は Haas-ja を使用して日本語を認識する PowerShell の例です。実行ファイルとモデルのパスは実際の環境に合わせて変更してください。

```powershell
& "C:\CrispASR\crispasr.exe" --server --backend haas -m "C:\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "C:\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081
```

`--backend cohere_v2` を使用する多言語認識の例は [`_start.multi.bat`](_start.multi.bat) を参照してください。使用する CrispASR のバージョンが対象のバックエンドと起動引数に対応していることを確認してください。

| 引数 | 用途 |
| --- | --- |
| `--vad --vad-model ...` | サーバー側の FireRedVAD を有効化 |
| `-vt 0.6` | 音声検出のしきい値。誤検出が多い場合は上げ、検出漏れが多い場合は下げる |
| `-vsd 300` | 最小無音時間（ms）。区間分割が早すぎる場合は上げ、より早く分割したい場合は下げる |
| `--port 8080` | この例で使用する HTTP サービスのポート |
| `--ws-port 8081` | WebSocket の基準ポート。Realtime エンドポイントは **8082** を使用 |

### 4. LiveTranslate の起動と接続

`start.bat` を実行します。CrispASR インストールモードでは、以前の設定でローカルエンジンを使用していた場合でも、CrispASR が自動的に選択されます。初回起動時はローカル ASR モデルの設定ウィザードを省略し、翻訳 API の設定に進みます。

**Settings → VAD / ASR** で以下の設定を確認してください。

| 項目 | 設定値 |
| --- | --- |
| Engine | `CrispASR` |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |
| Max speech | `8.0 s`（既定値） |

> この起動方法での Realtime API ポートは `--ws-port + 1` です。`/v1/realtime` を使用し、HTTP エンドポイントや 8081 は指定しないでください。

システムの既定または指定の音声出力デバイス（システム音声を無効化してマイクのみを使用することも可能）、翻訳元言語のヒント、翻訳先言語を選択し、必要に応じてキャプチャを開始または再開してください。ASR のステータスには接続中、接続済み（FireRedVAD）、または切断済みが表示されます。

### 5. 翻訳 API の設定

**Settings → Translation** でモデル設定を追加または編集し、使用するモデルとして選択します。

| 項目 | 設定例 |
| --- | --- |
| API Base | `http://127.0.0.1:1234/v1` |
| API Key | サービスの API キー（ローカルサービスでは受け付けられるダミー値を指定可能） |
| Model | 翻訳サービスが提供するモデル ID |
| Proxy | `none`、`system`、または任意のプロキシ URL |

翻訳サービスは別途起動する必要があります。

ローカル環境でのおすすめ翻訳モデル：

- [plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf) — 日本語と他言語の双方向翻訳に第一候補としておすすめします。英語から中国語への翻訳にもおすすめです。他の翻訳用途は未検証です。欧州言語への対応は比較的弱いことが分かっています。
- [Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf) — PLaMo-3 の翻訳品質が低い言語を補完するモデルとして使用します。

Chat Completions 互換 API を提供し、モデル固有のプロンプト形式に準拠する推論サービスまたはアダプターを使用してください。

**プライバシーとセキュリティ：** ローカル推論エンドポイントへのアクセスは信頼できるネットワークに制限してください。リモート ASR を利用する場合は音声、リモート翻訳を利用する場合はテキストと設定されたコンテキストが送信されます。サンプルの API キーは置き換え、実際のキーを設定ファイルやソースコードで公開しないでください。

### ワンクリック起動（推奨）

[`_start.ja.bat`](_start.ja.bat) と [`_start.multi.bat`](_start.multi.bat) は、日本語認識用および多言語認識用の Windows Terminal 起動スクリプトの例です。LiveTranslate、CrispASR、外部翻訳アダプターをそれぞれ独立したタブで起動します。使用前に実行ファイルのパス、モデルファイル、翻訳サービスの起動コマンドを変更してください。Windows Terminal およびスクリプトが参照する外部翻訳アダプターは本プロジェクトに同梱されていません。スクリプトを使用せず、各サービスを手動で起動することもできます。

## 音声区間分割と認識の仕組み

CrispASR が発話の開始・終了の検出と無音区間に基づく分割を担当します。CrispASR モードではローカルの Silero VAD、信頼度（Confidence）によるフィルタリング、逐次 ASR、ローカルのテキスト分割処理は使用しません。

**Max speech（最大発話時間）：** `Settings → VAD / ASR → Timing` で設定できます。既定値は `8.0 s`、設定範囲は `2.0–30.0 s` で、動作中にも変更可能です。`speech_started` イベントを受信すると、クライアントは送信済みの音声データ量から現在の発話区間の長さを計算します。自然な発話終了が先に検出された場合はサーバーが区間を commit します。上限まで発話が続いた場合は LiveTranslate が `input_audio_buffer.commit` を能動的に送信します。この設定は区間分割を制御するものであり、エンドツーエンドの遅延を保証するものではありません。

**Commit-only ASR：** クライアントは `session.created` イベントに `server_vad: true` が含まれることを要求し、`partial_transcription: true` を拒否します。`conversation.item.input_audio_transcription.completed` のみを処理し、逐次テキストイベントは無視します。そのため ASR の途中結果は字幕に表示されませんが、翻訳結果のストリーミング出力は引き続き利用できます。

**翻訳元言語：** オーバーレイで選択した翻訳元言語は翻訳用のヒントにすぎず、CrispASR には送信されず、ASR 結果のフィルタリングにも使用されません。認識言語はサーバーまたはモデルの設定で制御する必要があります。クライアントはサーバーが検出した言語ラベルを読み取りません。翻訳元と翻訳先に同じ言語を選択した場合は翻訳が省略されることがあります。

## 字幕表示時間

独立した字幕ウィンドウでは、翻訳文の長さに応じて最短表示時間を動的に決定します。認識結果と翻訳結果が短時間に連続して届いた際に、字幕が切り替わる速度が速すぎて読みにくくなることを防ぎます。

既定の設定は以下のとおりです。

| 翻訳文の長さ | 最短表示時間 |
| --- | ---: |
| 短文（5 文字未満） | 500 ms |
| 中文（5–29 文字） | 2000 ms |
| 長文（30 文字以上） | 4500 ms |

- **文字数の判定：** 原文ではなく、有効な翻訳文の行のうち最も長いものを基準とします。空白と句読点も含みます。
- **切り替えの遅延：** 現在の字幕が最短表示時間に達するまで、次の字幕の表示を遅らせます。
- **滞留の防止：** 待機中に新しい字幕を受信した場合、未表示の字幕を最新の字幕で置き換え、キューの蓄積による遅延の増大を防ぎます。
- **自動非表示：** 既定では最後の字幕更新から 5 秒後に自動で非表示になり、フェードアウト時間は 300 ms です。0 に設定すると自動非表示を無効にできます。
- **カスタマイズ：** 2 段階の文字数しきい値、3 段階の最短表示時間、自動非表示時間、アニメーション効果を**コントロールパネルの字幕設定**で調整できます。

最短表示時間は字幕の切り替えのみを制限し、ASR や翻訳処理をブロックしません。表示がスキップされた字幕も文字起こし履歴から削除されることはありません。自動非表示時間が最短表示時間より短い場合、字幕が先に非表示になることがあります。

## 音声キャプチャと字幕出力

- **システム音声：** `Settings → VAD / ASR → Audio` でシステムの既定または指定の出力デバイスを選択します。WASAPI loopback により、そのデバイスのミックス音声をキャプチャします。
- **マイク：** システムの既定または指定の入力デバイスを独立して選択し、システム音声とミキシングできます。マイクのみを使用する場合は Audio を Disabled に設定し、マイクを有効にしてください。
- **音声ソースの切り替え：** 動作中に音声デバイスを切り替えられます。切り替え時には旧音声ソースの未処理音声キューがクリアされます。
- **文字起こし：** 有効時（既定で有効）は、タイムスタンプ付きテキストが `transcripts/` 内の 3 ファイルに継続的に書き込まれます。Cache ページで継続保存を設定し、字幕設定でスタイルを調整できます。オーバーレイまたはシステムトレイのメニューから履歴をエクスポートできます。

> 旧バージョンからアップグレードする際は音声デバイス設定を再確認してください。サポートされなくなった旧音声ソースの識別子が残っている場合、別の WASAPI loopback デバイスにフォールバックする可能性があります。音声ソースを確認するまでキャプチャを開始しないでください。

## 従来の ASR エンジン

インストールモード `1` を選択すると従来の ASR エンジンを使用できます。設定で CrispASR モードと Normal モードを切り替えると、対応する依存パッケージのインストールと再起動が案内されます。既存の仮想環境は再利用されるため、CrispASR に切り替えてもインストール済みの PyTorch パッケージは自動削除されません。最小構成のクライアント環境が必要な場合は、新しいプロジェクト仮想環境を使用してください。

ローカル VAD、逐次認識、オプションのリアルタイム字幕プレビューは、対応する従来のエンジンでは引き続き利用できますが、CrispASR には適用されません。HTTP ベースの別方式の Remote Whisper 連携については [Remote ASR](REMOTE_ASR.md) を参照してください。

## トラブルシューティング

| 問題 | 対処方法 |
| --- | --- |
| 仮想環境が見つからない、またはインストールが未完了 | `install.bat` を実行し、使用するモードを選択してください。 |
| CrispASR が切断済みのまま | サーバーを起動し、ホスト、Realtime ポート、`/v1/realtime` のパスを確認してください。 |
| Server VAD が無効、または検出に失敗する | `--vad` を有効化し、FireRedVAD モデルのパスとサーバーログを確認してください。 |
| Partial transcription が拒否される | 対応する commit-only バックエンドまたはサーバー設定を選択してください。 |
| 区間分割が多すぎる、または遅すぎる | `-vt`、`-vsd`、`Max speech` を調整し、ASR と翻訳の遅延を個別に確認してください。 |
| 原文は表示されるが翻訳に失敗する | 翻訳 API、API キー、モデル ID、プロンプト、トークン予算を確認してください。 |
| 認識言語が正しくない | サーバーまたはモデルの言語設定を確認してください。オーバーレイの翻訳元言語は CrispASR の認識言語を制限しません。 |
| 推論が遅く、音声の欠落や再接続が発生する | サーバーログとモデルの速度を確認してください。送信待ちの音声キューが 12 秒を超えるとクライアントは再接続します。接続異常時にはバッファ内の音声が破棄される場合があります。 |

## ドキュメントと開発

- 従来の変更履歴：[English](i18n/CHANGELOG_en.md) · [中文](i18n/CHANGELOG_zh.md)
- 主要モジュール：`asr_crispasr.py`（WebSocket クライアント）、`dependency_mode.py`（インストールモード）、`audio_capture.py`（WASAPI）、`main.py`（パイプライン）、`translator.py`（翻訳）、`subtitle_overlay.py` / `subtitle_window.py`（字幕 UI）、`transcript_writer.py`（継続保存）。

クライアントの依存パッケージと pytest のインストール後、CrispASR の回帰テストを実行できます。

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/test_crispasr.py tests/test_dependency_mode.py
```

## 謝辞

- [LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) — オリジナルプロジェクト。
- [CrispASR](https://github.com/CrispStrobe/CrispASR) — 外部 ASR・VAD 推論フレームワーク。
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)、[FunASR](https://github.com/modelscope/FunASR)、[Anime-Whisper](https://huggingface.co/litagin/anime-whisper)、[Silero VAD](https://github.com/snakers4/silero-vad) — 従来のエンジン連携。

## ライセンス

[MIT License](LICENSE)。外部モデル、推論フレームワーク、サービスにはそれぞれのライセンスおよび利用規約が適用されます。
