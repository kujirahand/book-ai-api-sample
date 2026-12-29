// 画面の部品を取得する --- (※1)
const chatLog = document.getElementById("chatLog");
export const userInput = document.getElementById("userInput");
export const sendBtn = document.getElementById("sendBtn");
export const clearBtn = document.getElementById("clearBtn");

// チャットログを最下部へスクロールする --- (※2)
export function scrollToBottom() {
  chatLog.scrollTop = chatLog.scrollHeight;
}

// 画面にメッセージ吹き出しを追加する --- (※3)
export function appendMessage(role, text) {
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
  scrollToBottom();
  return content;
}

// 送信中はボタンを無効化し、終わったら入力欄に戻す --- (※4)
export function setBusy(busy) {
  sendBtn.disabled = busy;
  clearBtn.disabled = busy;
  if (!busy) userInput.focus();
}

// チャットログを空にする --- (※5)
export function clearLog() {
  chatLog.innerHTML = "";
  userInput.focus();
}
