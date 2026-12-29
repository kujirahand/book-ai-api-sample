import { readSse } from "./sse.js";
import {
  appendMessage, clearLog, scrollToBottom, setBusy,
  userInput, sendBtn, clearBtn,
} from "./ui.js";

// これまでの会話履歴を保持する配列 --- (※1)
const chatHistory = [];

// メッセージをサーバーへ送信してストリーミング受信する関数 --- (※2)
async function sendMessage() {
  if (sendBtn.disabled) return;
  const text = userInput.value.trim();
  if (!text) return;

  // 入力欄をクリアして操作ボタンを無効化する
  userInput.value = "";
  setBusy(true);

  // ユーザーのメッセージを画面と履歴配列に追加する --- (※3)
  appendMessage("user", text);
  chatHistory.push({ role: "user", content: text });

  // AI応答用の空の吹き出しを画面に準備する --- (※4)
  const aiContentDiv = appendMessage("assistant", "...");
  let aiFullText = "";
  let isCompleted = false;

  try {
    // 会話履歴全体をPOSTリクエストで送信する --- (※5)
    const response = await fetch("/api/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: chatHistory }),
    });
    if (!response.ok) {
      throw new Error(`サーバーエラー: ${response.status}`);
    }
    aiContentDiv.textContent = "";

    // 届いたデータを順に吹き出しへ反映する --- (※6)
    for await (const data of readSse(response)) {
      if (data.done) {
        isCompleted = true;
      } else if (data.text) {
        aiFullText += data.text;
        aiContentDiv.textContent = aiFullText;
        scrollToBottom();
      } else if (data.error) {
        aiContentDiv.textContent = `エラー: ${data.error}`;
        // 失敗したターンの発言を履歴から取り除いて終了する
        chatHistory.pop();
        return;
      }
    }

    // 正常完了時のみAIの返答を会話履歴に追加する --- (※7)
    if (isCompleted) {
      chatHistory.push({ role: "assistant", content: aiFullText });
    } else {
      // 途中で途切れた場合は不完全なターンを破棄する
      chatHistory.pop();
    }
  } catch (err) {
    aiContentDiv.textContent = `通信エラー: ${err.message}`;
    // エラー発生時は会話履歴の整合性を保つためユーザー発言を破棄する
    if (chatHistory.at(-1)?.role === "user") {
      chatHistory.pop();
    }
  } finally {
    setBusy(false);
  }
}

// イベントリスナーの登録 --- (※8)
sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keydown", (e) => {
  // ShiftキーなしのEnterキーで送信する(日本語入力の変換確定では送信しない)
  // SafariやWKWebViewではisComposingがfalseでもkeyCodeが229になる
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) {
    e.preventDefault();
    sendMessage();
  }
});

clearBtn.addEventListener("click", () => {
  // 生成中はクリア操作を受け付けない
  if (clearBtn.disabled) return;
  // 会話履歴をリセットして画面をクリアする --- (※9)
  chatHistory.length = 0;
  clearLog();
});
