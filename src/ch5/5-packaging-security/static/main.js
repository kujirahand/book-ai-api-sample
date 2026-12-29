// 画面の部品を取得する
const apiKeyEl = document.getElementById("apiKey");
const saveBtn = document.getElementById("saveBtn");
const deleteBtn = document.getElementById("deleteBtn");
const keyStatusEl = document.getElementById("keyStatus");
const questionEl = document.getElementById("question");
const askBtn = document.getElementById("askBtn");
const statusEl = document.getElementById("status");
const answerEl = document.getElementById("answer");

// キーの保存状態を画面に表示する
function showKeyStatus(result) {
  if (result.error) {
    keyStatusEl.textContent = "エラー: " + result.error;
  } else if (result.saved) {
    keyStatusEl.textContent = "保存済み: " + result.masked;
  } else {
    keyStatusEl.textContent = "キーは保存されていません";
  }
}

// 保存ボタンが押されたとき
async function onSave() {
  try {
    const result = await window.pywebview.api.save_key(apiKeyEl.value);
    showKeyStatus(result);
  } catch (e) {
    keyStatusEl.textContent = "エラー: " + e;
  } finally {
    // 成功でも失敗でも入力欄は空に戻して、画面にキーを残さない
    apiKeyEl.value = "";
  }
}

// 削除ボタンが押されたとき
async function onDelete() {
  try {
    const result = await window.pywebview.api.delete_key();
    showKeyStatus(result);
  } catch (e) {
    keyStatusEl.textContent = "エラー: " + e;
  }
}

// 質問ボタンが押されたとき
async function onAsk() {
  askBtn.disabled = true;
  statusEl.textContent = "AIが考え中です...";
  answerEl.textContent = "";
  try {
    const result = await window.pywebview.api.ask(questionEl.value);
    if (result.ok) {
      statusEl.textContent = "完了しました";
      // textContentなので安全に表示できる
      answerEl.textContent = result.answer;
    } else {
      statusEl.textContent = "エラー: " + result.error;
    }
  } catch (e) {
    statusEl.textContent = "エラー: " + e;
  }
  askBtn.disabled = false;
}

// pywebviewの準備ができてから初期化する
window.addEventListener("pywebviewready", async () => {
  saveBtn.disabled = false;
  deleteBtn.disabled = false;
  askBtn.disabled = false;
  saveBtn.addEventListener("click", onSave);
  deleteBtn.addEventListener("click", onDelete);
  askBtn.addEventListener("click", onAsk);
  // 起動時に保存状態を確認する
  showKeyStatus(await window.pywebview.api.get_key_status());
});
