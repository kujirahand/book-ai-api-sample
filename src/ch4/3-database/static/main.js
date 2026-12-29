import {
  authHeaders, doLogin, doLogout, restoreSession,
} from "./auth.js";

// 画面要素を取得して、他のモジュールから使えるようにする --- (※1)
export const authArea = document.getElementById("authArea");
export const appArea = document.getElementById("appArea");
export const userArea = document.getElementById("userArea");
export const currentUserSpan = document.getElementById("currentUser");
export const loginForm = document.getElementById("loginForm");
export const authMessage = document.getElementById("authMessage");
export const usernameInput = document.getElementById("usernameInput");
export const passwordInput = document.getElementById("passwordInput");
export const recordForm = document.getElementById("recordForm");
export const dateInput = document.getElementById("dateInput");
export const foodInput = document.getElementById("foodInput");
export const estimateBtn = document.getElementById("estimateBtn");
export const recordMessage = document.getElementById("recordMessage");
export const totalCalories = document.getElementById("totalCalories");
export const recordList = document.getElementById("recordList");

// ログイン／ログアウトに応じて画面を切り替える --- (※2)
export function showApp(username) {
  authArea.hidden = true;
  appArea.hidden = false;
  userArea.hidden = false;
  currentUserSpan.textContent = `${username} さん`;
}

export function showAuth(message = "") {
  authArea.hidden = false;
  appArea.hidden = true;
  userArea.hidden = true;
  authMessage.textContent = message;
}

// 今日の日付を YYYY-MM-DD 形式で返す（ブラウザのローカル時間） --- (※3)
function todayString() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

// 起動時に、日付入力へ今日の日付を入れる
dateInput.value = todayString();

// メッセージ欄に結果を表示する（失敗のときは赤字にする） --- (※4)
function showMessage(text, isError = false) {
  recordMessage.textContent = text;
  recordMessage.classList.toggle("error", isError);
}

function span(className, text) {
  const s = document.createElement("span");
  s.className = className;
  s.textContent = text;
  return s;
}

// 記録の一覧と合計を画面に表示する（推定と一覧取得で共通） --- (※5)
function renderRecords(data) {
  totalCalories.textContent = data.total_calories;
  recordList.innerHTML = "";
  for (const rec of data.records) {
    const li = document.createElement("li");
    li.append(span("record-food", rec.food),
      span("record-kcal", `${rec.calories} kcal`));
    recordList.appendChild(li);
  }
}

// AIでカロリーを推定して記録し、その日の一覧を表示する --- (※6)
async function estimateAndRecord(event) {
  event.preventDefault();
  const food = foodInput.value.trim();
  if (!food) {
    showMessage("食べ物の名前を入力してください", true);
    return;
  }
  estimateBtn.disabled = true;
  showMessage("AIが推定しています...");
  try {
    const response = await fetch("/api/estimate", {
      method: "POST",
      headers: authHeaders({ "Content-Type": "application/json" }),
      body: JSON.stringify({ food, date: dateInput.value }),
    });
    if (response.status === 401) {
      showMessage("");
      doLogout("ログインの有効期限が切れました。再度ログインしてください");
      return;
    }
    if (!response.ok) throw new Error(String(response.status));
    // 返ってきた記録の一覧と合計を表示する
    renderRecords(await response.json());
    foodInput.value = "";
    showMessage("推定して記録しました");
  } catch (err) {
    showMessage("カロリーを推定できませんでした", true);
  } finally {
    estimateBtn.disabled = false;
  }
}

// 日付入力の日の記録一覧と合計を、サーバーから取得して表示する --- (※7)
export async function loadRecords() {
  try {
    const date = encodeURIComponent(dateInput.value);
    const response = await fetch(`/api/records?date=${date}`, {
      headers: authHeaders(),
    });
    if (response.status === 401) {
      showMessage("");
      doLogout("ログインの有効期限が切れました。再度ログインしてください");
      return;
    }
    if (!response.ok) throw new Error(String(response.status));
    renderRecords(await response.json());
    showMessage("");
  } catch (err) {
    showMessage("記録を読み込めませんでした", true);
  }
}

// イベントリスナーの登録と起動時処理 --- (※8)
loginForm.addEventListener("submit", (e) => {
  e.preventDefault(); // ページの再読み込みを止める
  doLogin();
});
document.getElementById("logoutBtn").addEventListener("click", () => {
  doLogout();
});
recordForm.addEventListener("submit", estimateAndRecord);
dateInput.addEventListener("change", loadRecords);

// 起動時：保存済みトークンがあれば、そのまま記録画面を開く
restoreSession();
