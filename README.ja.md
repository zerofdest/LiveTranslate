# LiveTranslate
> [CrispASR](https://github.com/CrispStrobe/CrispASR) ブランチ  
> **One C++ binary, 154 backends — 73 of them TTS engines — plus multilingual text translation, zero Python dependencies.**

[English](README.md) · [繁體中文](README.zh_hant.md) · [简体中文](README.zh.md) · **日本語**

Windowsのシステム再生音声またはマイク入力音声をキャプチャし、リアルタイム翻訳字幕を生成。

## 主な特長
- **全モデルとUIをわずか3秒で起動。**
- **Vue 3 + Tauri 2による軽量WebUI、ZIP容量わずか23 MB。**
- **最新のモデルで音声認識から翻訳までローカルで処理。**
  - VAD と ASR のモデルはすべて CrispASR 経由で利用します。仕組み上は、さらに 40 種類以上のバックエンドと連携できます。
  - VAD には Silero VAD 6.3 と Euphon VAD-R の出力を平均するストリーミング方式を採用しています。Cohere 2 は単一のモデルで複数の言語を認識します。日本語に特化した Haas-ja v1.5 も利用できます。
  - 内蔵の起動機能から llama.cpp で翻訳モデルを実行できます。PLaMo 3 Translate 2B は主要言語間の翻訳を担当し、Hy-MT3 1.8B は対応範囲をより幅広い言語に広げます。
  - 翻訳モデルはワンクリックで起動でき、OpenAI 互換 API を通じて多くの外部翻訳ツールから利用できます。[YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher) との連携にも対応し、ライブ配信のチャットを直接翻訳できます。
- **無音区間に頼らず文を区切る Periodic モード。** ストリーミング ASR に伴う認識精度の低下を避けながら、複数人が途切れなく話す場面でも文を区切り、会話のテンポに追従できます。
- **マイク入力と OBS ライブ配信に対応。**

## 対応言語

LiveTranslate では、音声認識と翻訳の言語をそれぞれのメニューから選択できます。

| モデル | LiveTranslate で選択できる言語 |
| --- | --- |
| **Cohere Transcribe 2／2 Nano** · 認識 14 言語 | 日本語 `ja`、英語 `en`、中国語 `zh`、韓国語 `ko`、フランス語 `fr`、ドイツ語 `de`、スペイン語 `es`、ポルトガル語 `pt`、イタリア語 `it`、オランダ語 `nl`、ポーランド語 `pl`、ギリシャ語 `el`、アラビア語 `ar`、ベトナム語 `vi`。自動検出 `auto` も選択できます。 |
| **Haas-ja v1.5** · 認識 1 言語 | 日本語 `ja`。 |
| **PLaMo 3 Translate** · 翻訳先 15 言語 | 日本語 `ja`、英語 `en`、中国語（簡体字）`zh-hans`、中国語（繁体字）`zh-hant`、韓国語 `ko`、アラビア語 `ar`、ドイツ語 `de`、スペイン語 `es`、フランス語 `fr`、インドネシア語 `id`、イタリア語 `it`、オランダ語 `nl`、ロシア語 `ru`、タイ語 `th`、ベトナム語 `vi`。 |
| **Hy-MT3** · 翻訳先 33 言語 | 中国語（簡体字）`zh-hans`、中国語（繁体字）`zh-hant`、英語 `en`、日本語 `ja`、韓国語 `ko`、フランス語 `fr`、ドイツ語 `de`、イタリア語 `it`、スペイン語 `es`、ポルトガル語 `pt`、ロシア語 `ru`、ポーランド語 `pl`、チェコ語 `cs`、オランダ語 `nl`、ウクライナ語 `uk`、アラビア語 `ar`、ペルシャ語 `fa`、トルコ語 `tr`、ヘブライ語 `he`、ヒンディー語 `hi`、ベンガル語 `bn`、ウルドゥー語 `ur`、グジャラート語 `gu`、タミル語 `ta`、テルグ語 `te`、マラーティー語 `mr`、ベトナム語 `vi`、タイ語 `th`、マレー語 `ms`、インドネシア語 `id`、フィリピノ語 `tl`、クメール語 `km`、ビルマ語 `my`。 |

- **音声認識。** Cohere は中国語（普通話）、ギリシャ語、アラビア語、オランダ語の認識精度が比較的低めです。Haas-ja v1.5 は日本語の認識精度に優れています。
- **PLaMo 3 Translate。** LiveTranslate の言語メニューには、翻訳品質が比較的高い言語を掲載しています。中国語・日本語・英語間の翻訳品質は良好です。ロシア語を含む翻訳は比較的不得意です。
- **Hy-MT3。** タミル語 `ta`、マラーティー語 `mr`、ウルドゥー語 `ur`、ビルマ語 `my`、クメール語 `km`、テルグ語 `te` を含む翻訳は比較的不得意です。

## クイックスタート

1. [Releases](https://github.com/zerofdest/LiveTranslate/releases) から `Livetranslate-Windows-x64.zip` をダウンロードして展開し、`LiveTranslate.exe` を実行します。ソースコードから起動する場合は、[ソースコードからの起動手順](docs/INSTALLATION.md#run-from-source)を参照してください。
2. クイック設定は NVIDIA RTX 20 シリーズ以降や AMD Radeon など、一般向けの単体 GPU を 1 枚使用する環境専用です。ランタイムとモデルを自動でダウンロードします。複数の GPU やドライバー、内蔵 GPU を使う場合や、性能を細かく調整したい場合はカスタム設定を推奨します。 GPU の検出後、日本語特化または多言語対応を選び、**ダウンロード** を押します。
   同時にダウンロードするファイル数を選択できます（初期値は 4）。既定のフォルダー、`CRISPASR_PATH`、`LLAMA_CPP_PATH` または `LLAMA_PATH`、最後に `PATH` の順に確認し、条件を満たすエンジンを個別に再利用します。CUDA 版 llama.cpp を新たにインストールする場合、対応する `cudart` パッケージを必ず llama.cpp の ZIP の直後にキューに追加します。
3. カスタムを選んだ場合は、**設定 → VAD / ASR** で CrispASR のディレクトリ、ASR と 2 つの VAD モデルファイルに共通のモデルパス、ASR モデルを指定します。各モデルの横にあるダウンロードボタンからモデルを取得できます。続いて、再生デバイス、マイク、またはその両方を選びます。
4. ローカル翻訳を手動で設定するには、**設定 → 翻訳** で **llama.cpp Local** を選び、llama.cpp と GGUF モデルのディレクトリを指定します。既存の翻訳サービスを使う場合は、**OpenAI-compatible API** を選び、API のベース URL、モデル ID、サービスが要求する API キーを入力します。原文と翻訳先の言語を選んで **確認** を押し、音声を再生するかマイクに向かって話して、字幕が表示されることを確認します。

## Custom

### Windows x64 向け実行パッケージの選び方

**まず GPU の型番を確認し、次にドライバーが対応する CUDA バージョンを確認します。CrispASR と llama.cpp では、それぞれ異なるバックエンドを選択できます。** CrispASR の `crispasr-windows-x86_64-cuda13.zip` は CUDA 13.0、llama.cpp b13368 の CUDA 13 パッケージは CUDA 13.5 を使用します。NVIDIA の GPU を使用している場合は、`nvidia-smi` で GPU の型番と `CUDA Version`（新版では `CUDA UMD Version`）を確認できます。この項目は、ドライバーが対応する CUDA バージョンを示します。

下の表にはファイル名の末尾を記載しています。CrispASR の Windows x64 向け ZIP は `crispasr-windows-x86_64-`、llama.cpp の ZIP は `llama-b13368-bin-win-` で始まります。CrispASR は v0.8.62 以降を選んでください。このバージョンから Haas-ja v1.5 と Silero VAD 6.3／Euphon VAD-R の出力の平均化に対応しています。

#### NVIDIA の GPU

**基本的に、ドライバーが対応するCUDAバージョンが13.0未満の場合は、アップデートを推奨します。**

**理由は、バージョンが新しいこと、cu13のリリースパッケージのサイズが大幅に小さいこと、そしてCrispASRでは**`cuda13.zip`**一つにCLIとLIBの両方が含まれており、他のパッケージのように個別にダウンロードする必要がないことです。**


| GPU とドライバー | CrispASR の推奨パッケージ | llama.cpp の推奨パッケージ |
| --- | --- | --- |
| **RTX 50 シリーズ**（5060、5070 Ti、5090 など）、ドライバーが **CUDA 13.5 以降** に対応 | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip` |
| **RTX 50 シリーズ**、ドライバーが **CUDA 13.0–13.4** に対応 | `crispasr-windows-x86_64-cuda13.zip` | ドライバーを更新できない場合は、まず `vulkan-x64.zip` を使用します。CUDA を使いたい場合は、13.5 パッケージが CUDA のマイナーバージョン互換性で動作するか試せます。 |
| **RTX 50 シリーズ**、ドライバーが **CUDA 12.8–12.9** に対応 | `libcrispasr-windows-x86_64-cuda.tar.gz`。CUDA 12.8 を同梱し、Blackwell に対応。 | `vulkan-x64.zip`。CUDA 13.5 対応のドライバーに更新したら、CUDA 13.5 パッケージを選びます。 |
| **GTX 16／RTX 20、30、40 シリーズ**、ドライバーが **CUDA 13.5 以降** に対応 | `crispasr-windows-x86_64-cuda13.zip` | `cuda-13.5-x64.zip`。12.4 で安定稼働している環境では、そのまま使用できます。 |
| **同上**、ドライバーが **CUDA 13.0–13.4** に対応 | `crispasr-windows-x86_64-cuda13.zip` | まずは `cuda-12.4-x64.zip` が無難です。13.5 を使いたい場合は、同じドライバーで動作を試せます。 |
| **同上**、ドライバーが **CUDA 12.x** に対応 | **12.8 以降** は `libcrispasr-windows-x86_64-cuda.tar.gz`。**12.6 以上 12.8 未満** は `libcrispasr-windows-x86_64-cuda126.tar.gz`。**12.4–12.5** でドライバーを更新できない場合は、まず `libcrispasr-windows-x86_64-vulkan.tar.gz` を使用します。 | ドライバーが **12.4 以降** に対応していれば `cuda-12.4-x64.zip`。それより古く、ドライバーを更新できない場合は、まず `vulkan-x64.zip` を使用します。 |
| **GTX 10 シリーズ（Pascal）または TITAN V（Volta）** | ドライバーが **12.8 以降** に対応していれば `libcrispasr-windows-x86_64-cuda.tar.gz`、**12.6 以上 12.8 未満** なら `libcrispasr-windows-x86_64-cuda126.tar.gz`。古いドライバーではまず Vulkan を試せます。 | `cuda-12.4-x64.zip` を選び、GPU で推論できることを確認します。動作しない場合は `vulkan-x64.zip` を使用します。 |
| **GTX 750 Ti、GTX 960 などの Maxwell GPU** | グラフィックスドライバーが Vulkan のコンピュート処理に対応していれば `libcrispasr-windows-x86_64-vulkan.tar.gz`、対応していなければ CPU 版を使用します。CrispASR の Windows 用 CUDA 12 ビルドは Pascal 以降に対応します。 | まず `vulkan-x64.zip` を試し、Vulkan を利用できない場合は `cpu-x64.zip` を使用します。 |

**CUDA 13.0–13.4 に対応するドライバーでも、13.5 のパッケージが動作する場合があります。** NVIDIA は CUDA 13.5 を **R620** に対応付けています。**R580 以降** の CUDA 13.x 対応ドライバーでも、一定の条件下で同じメジャーバージョンの、より新しい CUDA アプリケーションを実行できます。アプリケーションが新しいドライバーの機能を必要とする場合や、古いドライバーで新しい PTX を実行時にコンパイルする必要がある場合は、動作しないことがあります。RTX 50 シリーズでは GPU アーキテクチャにも注意が必要です。CUDA 12.4 は Blackwell 向けにカーネルをネイティブコンパイルできず、互換性のある PTX で実行できるかはパッケージのビルド方法に依存します。そのため、RTX 50 シリーズでは CUDA 13.5 か Vulkan を優先します。GTX 10 シリーズなどの旧型 GPU では、CUDA 13 と表示される場合でも、対象のアーキテクチャに対応した CUDA 12 パッケージを使用します。

> **CrispASR の CUDA パッケージ。** 初回インストールでは、対応する CUDA ランタイム DLL を同梱した `libcrispasr-windows-x86_64-cuda.tar.gz`、`libcrispasr-windows-x86_64-cuda126.tar.gz`、`crispasr-windows-x86_64-cuda13.zip` のいずれかを選びます。`-non-cuda` は DLL を省いた軽量パッケージで、同じバージョンの DLL を用意済みの環境向けです。CUDA 12.6 と 12.8 では DLL のファイル名が同じなので、それぞれのパッケージに対応する DLL を使用してください。LiveTranslate はまず CrispASR のディレクトリから DLL を読み込み、CUDA ランタイム DLL が不足する場合は `CUDA_PATH`（`bin/x64`、`bin` を含む）、次いで `PATH` を検索します。DLL 読み込み時に CUDA のバージョンを個別に検証することはありません。

#### AMD、Intel、CPU のみの環境
**基本的に、これらの選択肢の中ではAMD GPU以外のハードウェアは推奨しません。** 本プロジェクトでは、低性能なハードウェア向けの最適化や対応を行っていません。主な理由は、現時点で最高水準の軽量モデルである[TinyASR](https://huggingface.co/TelegramMessenger/TinyASR)でさえ、公式ベンチマークにおいてCohere2の約2倍の認識誤りが報告されており、実用上許容できる認識精度には到底達していないためです。

UPDATE: まあ、[peel-listen-1](https://huggingface.co/BananaPeelLabs/peel-listen-1)はだいぶ実用的になったようですが、翻訳モデルにはまだかなり問題があります。[VoxNexus-MT-0.6B](https://huggingface.co/voxnexusai/VoxNexus-MT-0.6B-GGUF)と組み合わせられればいいのですが、デスクトップ環境への対応はまだかなり微妙なようです。自分の環境でCPU推論を試したところ、1文あたり1秒ほどの遅延が発生することも珍しくありません（しかも、コンテキスト非対応の単文翻訳でこの速度です）。なので、実用面ではまだ厳しいですね。

| 主なハードウェア | CrispASR の推奨パッケージ | llama.cpp の推奨パッケージ |
| --- | --- | --- |
| **AMD RX 6600／6700 XT／6800 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz`。AMD のグラフィックスドライバーを使用します。 | `vulkan-x64.zip` |
| **AMD RX 7800 XT／7900 XTX／9070 XT** | `libcrispasr-windows-x86_64-vulkan.tar.gz` | まず `vulkan-x64.zip` を使用します。GPU とドライバーが `rocm-10.0-x64.zip` に対応している場合は、実際に使う翻訳モデルで処理の遅延を比較できます。 |
| **Intel Arc A750／A770／B580** | `libcrispasr-windows-x86_64-vulkan.tar.gz`。Intel のグラフィックスドライバーを使用します。 | まず `vulkan-x64.zip` を使用します。Windows 11 では `sycl-x64.zip` と比較できます。特に Vulkan の互換性や速度に問題がある場合に試してください。 |
| **比較的新しい内蔵 GPU のみ**（Radeon 780M／890M、Core Ultra 内蔵の Arc など） | まず `libcrispasr-windows-x86_64-vulkan.tar.gz` を使用できます。共有メモリに余裕がない場合は、ASR を CPU で実行します。 | まず `vulkan-x64.zip` を小さめの翻訳モデルと組み合わせます。内蔵 GPU での推論に時間がかかる場合は `cpu-x64.zip` を使用します。 |
| **旧型の Intel UHD、利用可能な GPU がない環境、または CPU のみを使用する場合** | AVX2 と FMA に対応する CPU では `libcrispasr-windows-x86_64.tar.gz`、旧型 CPU では `libcrispasr-windows-x86_64-cpu-legacy.tar.gz` を選びます。どちらもパッケージに対応するバージョンの DLL が必要です。 | `cpu-x64.zip` |

AMD と Intel では、**Vulkan から始めると導入が容易です**。ROCm と SYCL の性能は、ドライバー、モデル、量子化によって変わります。比較する場合は、同じ GGUF を使い、LiveTranslate で短い文を翻訳する際の遅延を測定してください。Intel の `openvino-2026.5-x64.zip` はデフォルトで CPU を使用します。対象モデルと GPU／NPU の互換性を確認してから選択してください。
### CrispASRのソースビルド

ソースビルドが必要な理由：

CrispASRでは、新しいモデルへの対応や比較的大きなバグ修正が行われても、すぐに新しいリリースが公開されるわけではありません。実際、本プロジェクトでHaas-ja-v1.5への対応とデュアルVAD設定の実装が完了した時点でも、CrispASRでは関連機能を含むリリースv0.8.62がまだ公開されていません。そのため、現時点では本プロジェクト内蔵のCrispASRダウンロード機能で旧バージョンのリリースしか取得できず、**VADなど、本プロジェクトの基本機能の一部を利用できません。**

公式ビルド手順：
https://github.com/CrispStrobe/CrispASR/blob/main/docs/install.md#windows-convenience-scripts

CrispASRのビルド用に、より完成度の高い2つのバッチスクリプトを作成しました：
[check-environment.bat](docs/check-environment.bat)、[build-crispasr.bat](docs/build-crispasr.bat)。

- [CrispASR](https://github.com/CrispStrobe/CrispASR) または自身のフォークを任意の場所にクローンし、2つのバッチスクリプトをCrispASRフォルダと同じ階層（フォルダの外側）に配置してください。
- `check-environment.bat` を実行し、ビルド環境の問題を解消してください。
- ビルドターゲットに応じて `build-crispasr.bat` を実行してください。
  - RTX 50シリーズ向け：`build-crispasr.bat rtx50 -j 16`
  - 汎用CUDA向け：`build-crispasr.bat cuda -j 16`
  - Vulkan向け：`build-crispasr.bat vulkan -j 16`
  - `-j` はビルド時の並列ジョブ数を指定するオプションです。CPUへの負荷が高すぎる場合は、この値を小さくしてください。
## OBS と YouTubeLiveChatFlusher

- **OBS。** **設定 → 字幕** で OBS 字幕を有効にし、設定を適用します。OBS で **ブラウザソース** を追加し、LiveTranslate に表示されたローカル URL（デフォルトは `http://127.0.0.1:8765/`）を貼り付けます。ソースのサイズは、まず **1920 × 300** に設定します。字幕ソースを映像ソースの上に配置してください。デスクトップの字幕ウィンドウを非表示にしても、OBS 字幕は独立して動作します。
- **YouTubeLiveChatFlusher。** 内蔵のローカル翻訳モデルを起動し、**設定 → 翻訳** から Chat Completions の完全な URL をコピーします。Flusher で **POST**、**OpenAI-compatible API**、**OpenAI** のレスポンス形式を選び、URL を貼り付けて API キーに `flusher` を入力します。モデル ID の入力が必要な場合は、選択済みのモデルの ID を指定します。翻訳言語は LiveTranslate で設定します。他の OpenAI 互換ツールでは、末尾が `/v1` のベース URL と、`GET /v1/models` に表示されるモデル ID を利用できます。Hy-MT3 のゲートウェイポートは再起動後に変わる場合があります。その際は URL をコピーし直してください。[設定の詳細](docs/INSTALLATION.md)
  - **YouTubeLiveChatFlusherやその他の外部翻訳プロジェクト・ツールと連携する場合は、`--parallel`を4に設定し、`--ctx-size`と`-n-predict`をそれぞれ元の値の約4倍にすることを推奨します。**

## モデル評価とベンチマーク

プロジェクトのレポートでは、**PLaMo 3 Translate 2B と Hy-MT3 1.8B の比較**、**過去の発話をコンテキストに含める際の形式**、**直前の原文を 0、3、6、8 セグメント渡した場合の違い**を取り上げています。日本語のライブ配信を中国語（繁体字）に翻訳したプロジェクト内のテストでは、PLaMo 3 2B の翻訳結果がより安定していました。PLaMo で同種のコンテンツを翻訳する場合は、まず直前の原文 3 セグメントから試せます。[ベンチマーク一覧](docs/benchmark/README.md)

## パラメーター設定

Periodic モードの最小無音時間は、設定変更の影響を把握している場合にのみ変更してください。

| パラメーター | 用途 |
| --- | --- |
| VAD の正／負しきい値 | 正しきい値に達すると発話状態に入り、負しきい値を下回ると発話終了の判定を開始します。デフォルトはそれぞれ 0.50 と 0.35 です。 |
| 最小発話時間／最小無音時間 | 短い物音を除外し、無音が設定した時間だけ続いたら発話の終了を確定します。最小発話時間はデフォルトで 320 ms、最小無音時間は Periodic モードで 1000 ms、無音を基準に区切るモードで 250 ms です。 |
| Periodic ASR／間隔／Max speech | 新しい発話が始まって 2 秒後に初回のチェックを行い、その後は設定した間隔（デフォルトは 2000 ms）でチェックします。Max speech は現在の認識ウィンドウの長さを制限します。デフォルトは Periodic モードで 10 秒、無音を基準に区切るモードで 5 秒です。 |
| 言語ごとの ASR モデル | 日本語にはデフォルトで Haas-ja v1.5 を使用します。他の言語と自動検出には、設定した多言語モデルを使用します。Cohere Nano のモデルファイルはより小さくなっています。 |
| Context size／Max generation／Parallel | それぞれ llama.cpp のコンテキスト容量、リクエストごとの最大生成トークン数、サーバーの並列処理スロット数を設定します。ローカル翻訳のデフォルトは 768 トークン、384 トークン、1 スロットです。 |
| Port／Cache RAM／Timeout | ローカルポート、llama.cpp のプロンプトキャッシュに使えるメインメモリの上限、翻訳リクエストの待ち時間を設定します。PLaMo のゲートウェイのデフォルトポートは 9999 です。Hy-MT3 では設定したポートを推論サーバーに割り当て、ゲートウェイには別のポートを使用します。 |
| 原文の履歴／用語集／プロンプト／サンプリング | 翻訳時に参照する過去の発話、訳語、翻訳指示、出力のばらつきを調整します。内蔵ローカル翻訳では、デフォルトで直前の原文 3 セグメントを使用します（[評価結果](docs/benchmark/plamo_history_values.en.md)）。利用できるオプションはバックエンドとモデルによって異なります。 |
| 字幕レイヤーとスタイル | 原文と翻訳文のレイヤー、追加の翻訳先言語、フォント、レイアウト、表示時間、OBS 出力を設定します。 |

すべての項目、デフォルト値、設定範囲は[設定リファレンス](docs/SETTINGS.md)を参照してください。

## 技術ドキュメント

- [アーキテクチャと処理フロー](docs/ARCHITECTURE.md)では、音声の取り込み、ネイティブ推論、Periodic モードでの分割、翻訳リクエストの振り分け、設定の適用、字幕の同期について説明します。
- [インストールと連携](docs/INSTALLATION.md)では、実行パッケージの選び方、ソースコードからの起動、翻訳ゲートウェイ、Flusher と OBS の設定方法を説明します。
- [設定リファレンス](docs/SETTINGS.md)では、VAD、ASR、ローカルモデル、API、用語集、表示設定の各項目を説明します。

## 謝辞


- [CrispASR](https://github.com/CrispStrobe/CrispASR) はネイティブ音声認識と VAD を提供します。本プロジェクトでは [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF)、[Haas-ja](https://huggingface.co/cstr/Haas-ja-v1.5-GGUF)、[Silero VAD](https://github.com/snakers4/silero-vad)、[Euphon VAD-R](https://huggingface.co/tetiai/euphon-vad-r-GGUF) を使用しています。
- [llama.cpp](https://github.com/ggml-org/llama.cpp) で [Preferred Networks の PLaMo 3 Translate](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF) と [Tencent Hunyuan の Hy-MT3](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF) を実行します。
- デスクトップ UI には [Tauri](https://tauri.app/) と [Vue](https://vuejs.org/) を採用しています。音声処理には [PyAudioWPatch](https://github.com/s0d3s/PyAudioWPatch) と、[SpeexDSP](https://github.com/xiph/speexdsp) を参考に実装したリサンプラーを使用しています。字幕は [OBS Studio](https://obsproject.com/)、テキスト翻訳は [YouTubeLiveChatFlusher](https://github.com/ys-j/YoutubeLiveChatFlusher) と連携できます。

## ライセンス

LiveTranslate は [BSD 3-Clause License](LICENSE) で公開しています。サードパーティのランタイム、ライブラリ、モデルの重みには[それぞれのライセンス](THIRD-PARTY-NOTICES.txt)が適用されます。
