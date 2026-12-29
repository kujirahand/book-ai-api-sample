# 6-claude-api

統一ライブラリ`llm-ai-api`を使って、Claude APIを直接呼び出すサンプルです。

## ファイル構成

| ファイル | 説明 |
|---|---|
| [hello_claude.py](hello_claude.py) | Claudeにメッセージを送り、返答を表示するプログラム |
| [claude_chat.py](claude_chat.py) | 会話履歴とストリーミング出力に対応したチャットアプリ |
| [.python-version](.python-version) | 使用するPythonのバージョンの指定 |
| [pyproject.toml](pyproject.toml) | プロジェクトの設定と、使用するライブラリの一覧 |
| [uv.lock](uv.lock) | ライブラリのバージョンを固定するファイル（uvが自動で作成） |

## 環境変数の登録

AnthropicのAPIキーを、環境変数`ANTHROPIC_API_KEY`に登録します。`llm-ai-api`が自動的に読み込みます。

```bash
# macOS / Linux
export ANTHROPIC_API_KEY="（AnthropicのAPIキー）"
```

```powershell
# Windows（PowerShell）
$env:ANTHROPIC_API_KEY = "（AnthropicのAPIキー）"
```

## 使い方

ターミナルでこのフォルダに移動し、次のコマンドを実行します。

```bash
# Claude APIの呼び出し
uv run python hello_claude.py

# チャットアプリの実行（「exit」と入力すると終了）
uv run python claude_chat.py
```

## claude_chat.pyの解説

(※1) では、関数llmに「anthropic:claude-haiku-latest」を指定してクライアントを作成します。

(※2) では、AIの振る舞いを指示するシステムプロンプトを変数「system_prompt」に設定します。

(※3) の変数「messages」は、やり取りの履歴を順番に保持するリストです。

(※4) のループで、ユーザーからの入力を繰り返し受け付けます。

(※5) では、ユーザーの発言を辞書形式でリスト「messages」へ追加します。

(※6) では、メソッドchat_streamを呼び出し、Claudeからの応答を少しずつ受け取りながら画面に表示します。

(※7) では、受け取った回答全文を履歴へ追加します。これにより、次の質問でもこれまでの文脈を引き継げます。エラーが発生したときは、失敗した発言を履歴から取り除きます。
