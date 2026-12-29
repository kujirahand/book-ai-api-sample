import {
  authMessage,
  loadRecords,
  passwordInput,
  recordList,
  showApp,
  showAuth,
  totalCalories,
  usernameInput,
} from "./main.js";

// ログイン状態（JWTトークン）をブラウザに保持する --- (※1)
// トークン自体は「ログインの証明書」であり、APIキーは含まれない
export let accessToken = localStorage.getItem("accessToken") || "";
let currentUsername = localStorage.getItem("currentUsername") || "";

// 認証が必要なAPIを呼ぶときの共通ヘッダー --- (※2)
export function authHeaders(extra = {}) {
  return { Authorization: `Bearer ${accessToken}`, ...extra };
}

// ログインフォームの内容を送信する --- (※3)
export async function doLogin() {
  const username = usernameInput.value.trim();
  const password = passwordInput.value;
  try {
    const response = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      authMessage.textContent = "ユーザー名かパスワードが違います";
      return;
    }
    // トークンを保存して記録画面へ進む
    accessToken = data.access_token;
    currentUsername = data.username;
    localStorage.setItem("accessToken", accessToken);
    localStorage.setItem("currentUsername", currentUsername);
    passwordInput.value = "";
    showApp(currentUsername);
    loadRecords();
  } catch (err) {
    authMessage.textContent = `通信エラー: ${err.message}`;
  }
}

// 起動時に、保存済みのトークンからログイン状態を復元する --- (※4)
export function restoreSession() {
  if (accessToken) {
    showApp(currentUsername);
    loadRecords();
  } else {
    showAuth();
  }
}

// ログアウトして、ログイン画面へ戻す --- (※5)
export function doLogout(message = "") {
  accessToken = "";
  currentUsername = "";
  localStorage.removeItem("accessToken");
  localStorage.removeItem("currentUsername");
  recordList.innerHTML = "";
  totalCalories.textContent = "0";
  showAuth(message);
}
