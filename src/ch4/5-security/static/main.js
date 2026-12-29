// 画面要素を取得する --- (※1)
const recordForm = document.getElementById("recordForm");
const dateInput = document.getElementById("dateInput");
const foodInput = document.getElementById("foodInput");
const estimateBtn = document.getElementById("estimateBtn");
const recordMessage = document.getElementById("recordMessage");
const totalCalories = document.getElementById("totalCalories");
const recordList = document.getElementById("recordList");

// 今日の日付を YYYY-MM-DD 形式で返す（ブラウザのローカル時間） --- (※2)
function todayString() {
  const now = new Date();
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

// メッセージ欄に結果を表示する（失敗のときは赤字にする） --- (※3)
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

// 記録の一覧と合計を画面に表示する（推定と一覧取得で共通） --- (※4)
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

// AIでカロリーを推定して記録し、その日の一覧を表示する --- (※5)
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
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ food, date: dateInput.value }),
    });
    if (response.status === 401) {
      location.href = "/";
      return;
    }
    if (response.status === 429) {
      showMessage("回数の上限です。しばらくしてからお試しください。", true);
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

// 日付入力の日の記録一覧と合計を、サーバーから取得して表示する --- (※6)
async function loadRecords() {
  try {
    const date = encodeURIComponent(dateInput.value);
    const response = await fetch(`/api/records?date=${date}`);
    if (response.status === 401) {
      location.href = "/";
      return;
    }
    if (!response.ok) throw new Error(String(response.status));
    renderRecords(await response.json());
    showMessage("");
  } catch (err) {
    showMessage("記録を読み込めませんでした", true);
  }
}

// イベントリスナーの登録と起動時処理 --- (※7)
// 記録画面のときだけ要素が存在するので、その場合だけ処理する
if (recordForm) {
  recordForm.addEventListener("submit", estimateAndRecord);
  dateInput.addEventListener("change", loadRecords);
  dateInput.value = todayString();
  loadRecords();
}
