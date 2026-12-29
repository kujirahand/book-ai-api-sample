// 画面の部品を取得する --- (※1)
const chatLog = document.getElementById("chatLog");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearBtn = document.getElementById("clearBtn");

// これまでの会話履歴を保持する配列 --- (※2)
const chatHistory = [];

// 画面にメッセージ吹き出しを追加する --- (※3)
function appendMessage(role, text) {
  const msgDiv = document.createElement("div");
  msgDiv.className = `message ${role}`;
  const label = document.createElement("div");
  label.className = "sender-label";
  label.textContent = role === "user" ? "あなた" : "AI";
  const content = document.createElement("div");
  content.className = "text-content";
  content.textContent = text;
  msgDiv.appendChild(label);
  msgDiv.appendChild(content);
  chatLog.appendChild(msgDiv);
  chatLog.scrollTop = chatLog.scrollHeight;
  return content;
}

// 送信中はボタンを無効化する
function setBusy(busy) {
  sendBtn.disabled = busy;
  clearBtn.disabled = busy;
  if (!busy) userInput.focus();
}

// メッセージを送信してAIの返答を受け取る --- (※4)
async function sendMessage() {
  if (sendBtn.disabled) return;
  const text = userInput.value.trim();
  if (!text) return;
  userInput.value = "";
  setBusy(true);

  // ユーザーの発言を画面と履歴に追加する --- (※5)
  appendMessage("user", text);
  chatHistory.push({ role: "user", content: text });
  const aiContentDiv = appendMessage("assistant", "考え中...");

  try {
    // 会話履歴全体をPOSTで送信する --- (※6)
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: chatHistory }),
    });
    if (!response.ok) {
      throw new Error(`サーバーエラー: ${response.status}`);
    }
    const data = await response.json();

    // 返答を表示し、AIの発言も履歴に追加する --- (※7)
    aiContentDiv.textContent = data.reply;
    chatHistory.push({ role: "assistant", content: data.reply });
  } catch (err) {
    aiContentDiv.textContent = `通信エラー: ${err.message}`;
    // 失敗したターンは履歴から取り除き、整合性を保つ
    chatHistory.pop();
  } finally {
    setBusy(false);
    chatLog.scrollTop = chatLog.scrollHeight;
  }
}

// イベントリスナーを登録する --- (※8)
sendBtn.addEventListener("click", sendMessage);
userInput.addEventListener("keydown", (e) => {
  // 日本語入力の変換確定Enterでは送信しない
  // (SafariやWKWebViewではisComposingがfalseでもkeyCodeが229になる)
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) {
    e.preventDefault();
    sendMessage();
  }
});

// 会話をリセットする --- (※9)
clearBtn.addEventListener("click", () => {
  if (clearBtn.disabled) return;
  chatHistory.length = 0;
  chatLog.innerHTML = "";
  userInput.focus();
});
