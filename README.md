# AI API本サンプル

書籍『Pythonで作るAIアプリ/AIサービス』のサンプルプログラムです。

## ダウンロード方法

ページ上部の「Code」ボタンから「Download ZIP」を選んでダウンロードし、任意のフォルダへ展開してください。Gitを使う場合は、次のコマンドで取得できます。

```sh
git clone https://github.com/kujirahand/book-ai-api-sample.git
```

## フォルダ構成

サンプルは、章ごとに`src`フォルダに収録しています。章の中のフォルダ名は、本書の節番号に対応しています。

| フォルダ | 内容 |
|---|---|
| [src/ch0](src/ch0/) | コラム |
| [src/ch1](src/ch1/) | PythonからAI APIを使ってみよう |
| [src/ch2](src/ch2/) | AIで仕事を自動化するアプリを作ろう |
| [src/ch3](src/ch3/) | AIを活用したWebサービスを作ろう |
| [src/ch4](src/ch4/) | 発展的なWebサービスを作ろう |
| [src/ch5](src/ch5/) | AIでゲームやデスクトップアプリを作ろう |
| [src/ch6](src/ch6/) | AIエージェントとGit/GitHub |
| [src/ch7](src/ch7/) | 発展的なAIアプリを作ろう |

## 実行前の準備 - APIキーを環境変数に設定

**AIを呼び出すサンプルを実行するには、環境変数にAPIキーを設定する必要があります。** サンプルは、環境変数からAPIキーを自動で読み込みます。

| 環境変数 | 使用するサンプル | APIキーの取得先 |
|---|---|---|
| `OPENROUTER_API_KEY` | 1章4節（`src/ch1/4-openrouter`）と、2章以降のほとんどのサンプル | [OpenRouter](https://openrouter.ai/) |
| `OPENAI_API_KEY` | 1章5節（`src/ch1/5-other-providers`）のOpenAIのサンプル | [OpenAI](https://platform.openai.com/) |
| `ANTHROPIC_API_KEY` | 1章5節（`src/ch1/5-other-providers`）のClaude APIのサンプル | [Claude Console](https://platform.claude.com/) |

まずは`OPENROUTER_API_KEY`を設定してください。2章以降のサンプルは、特に断りがない限り、このキーだけで動かせます。なお、1章5節のローカルLLMのサンプルには、APIキーは不要です。また、5章5節（`src/ch5/5-packaging-security`）は、環境変数ではなく、アプリの設定画面からAPIキーを登録します。

macOS/Linuxの場合は、ターミナルで次のコマンドを実行します。

```sh
export OPENROUTER_API_KEY="取得したAPIキー"
```

Windowsの場合は、PowerShellで次のコマンドを実行します。

```powershell
$env:OPENROUTER_API_KEY="取得したAPIキー"
```

この方法で設定した値は、ターミナルを閉じると消えます。設定を残したい場合は、macOS/Linuxでは`~/.zshrc`や`~/.bashrc`に上記の1行を追記し、Windowsでは「環境変数」の設定画面から登録してください。

> [!WARNING]
> APIキーは、パスワードと同じ秘密情報です。プログラムに直接書き込んだり、GitHubに公開したりしないでください。また、APIの利用には料金がかかる場合があります。

## 実行方法

Pythonの環境管理には[uv](https://docs.astral.sh/uv/)を使います。APIキーを設定したターミナルで、サンプルのフォルダへ移動して、`uv run`で実行します。

```sh
cd src/ch1/4-openrouter
uv run hello_openrouter.py
```

認証エラーが表示されたときは、環境変数の名前とAPIキーが正しいか、余計な空白が入っていないかを確認してください。

詳しい手順は、本書の各節と、各フォルダのREADME.mdを参照してください。

## ライセンス

[MIT License](LICENSE)
