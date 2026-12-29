// 画面の部品を取得する --- (※1)
const questionEl = document.getElementById("question");
const askBtn = document.getElementById("askBtn");
const fileBtn = document.getElementById("fileBtn");
const statusEl = document.getElementById("status");
const answerEl = document.getElementById("answer");

// ボタンの有効・無効をまとめて切り替える --- (※2)
function setBusy(busy) {
  askBtn.disabled = busy;
  fileBtn.disabled = busy;
}

// 結果を画面に表示する(textContentなので安全) --- (※3)
function showResult(result, prefix) {
  if (result.ok) {
    statusEl.textContent = prefix || "完了しました";
    answerEl.textContent = result.answer;
  } else {
    statusEl.textContent = "エラー: " + result.error;
    answerEl.textContent = "";
  }
}

// 質問ボタンが押されたとき --- (※4)
async function onAsk() {
  const question = questionEl.value;
  setBusy(true);
  statusEl.textContent = "AIが考え中です...";
  answerEl.textContent = "";
  try {
    const result = await window.pywebview.api.ask(question);
    showResult(result);
  } catch (e) {
    statusEl.textContent = "エラー: " + e;
  }
  setBusy(false);
}

// ファイル要約ボタンが押されたとき --- (※5)
async function onFile() {
  setBusy(true);
  statusEl.textContent = "AIが考え中です...";
  answerEl.textContent = "";
  try {
    const result = await window.pywebview.api.summarize_file();
    showResult(result, "要約しました: " + result.name);
  } catch (e) {
    statusEl.textContent = "エラー: " + e;
  }
  setBusy(false);
}

// pywebviewの準備ができてからボタンを有効にする --- (※6)
window.addEventListener("pywebviewready", () => {
  askBtn.disabled = false;
  fileBtn.disabled = false;
  askBtn.addEventListener("click", onAsk);
  fileBtn.addEventListener("click", onFile);
});
