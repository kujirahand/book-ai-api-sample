// 画面の部品を取得する --- (※1)
const openBtn = document.getElementById("openBtn");
const askForm = document.getElementById("askForm");
const askBtn = document.getElementById("askBtn");
const questionEl = document.getElementById("question");
const statusEl = document.getElementById("status");
// 表示中のグラフ(作り直すときにshowChartで破棄する)
let chartObj = null;
// 状態表示を更新する --- (※2)
function setStatus(text) {
  statusEl.textContent = text;
}
// テーブル一覧をサイドバーに描画する(textContentなので安全) --- (※3)
function showTables(tables) {
  const box = document.getElementById("tables");
  box.textContent = "";
  for (const [name, cols] of Object.entries(tables)) {
    const div = document.createElement("div");
    div.className = "table-box";
    const title = document.createElement("b");
    title.textContent = name;
    div.appendChild(title);
    for (const col of cols) {
      const span = document.createElement("span");
      span.textContent = col.name + " (" + col.type + ")";
      div.appendChild(span);
    }
    box.appendChild(div);
  }
}
// 結果をテーブルとして描画する --- (※4)
function showTable(columns, rows) {
  const table = document.getElementById("result");
  table.textContent = "";
  const head = table.insertRow();
  for (const col of columns) {
    const th = document.createElement("th");
    th.textContent = col;
    head.appendChild(th);
  }
  for (const row of rows) {
    const tr = table.insertRow();
    for (const value of row) {
      tr.insertCell().textContent = value === null ? "" : value;
    }
  }
}
// グラフを描画する(既存のグラフは破棄する) --- (※5)
function showChart(type, columns, rows) {
  if (chartObj) { chartObj.destroy(); chartObj = null; }
  if (type === "none" || columns.length < 2) return;
  chartObj = new Chart(document.getElementById("chart"), {
    type: type,
    data: {
      labels: rows.map((r) => String(r[0])),
      datasets: [{ label: columns[1], data: rows.map((r) => Number(r[1])) }],
    },
    options: { maintainAspectRatio: false },
  });
}
// DBファイルを開くボタンが押されたとき --- (※6)
async function onOpen() {
  const result = await window.pywebview.api.open_db();
  if (!result.ok) { setStatus(result.error); return; }
  document.getElementById("dbName").textContent = result.name;
  showTables(result.tables);
  setStatus("");
}
// 質問するボタンが押されたとき --- (※7)
async function onAsk() {
  const question = questionEl.value.trim();
  if (!question) return;
  askBtn.disabled = true;
  setStatus("AIが考え中...");
  const result = await window.pywebview.api.ask(question);
  askBtn.disabled = false;
  if (!result.ok) { setStatus("エラー: " + result.error); return; }
  setStatus("");
  document.getElementById("sql").textContent = result.sql;
  showTable(result.columns, result.rows);
  showChart(result.chart, result.columns, result.rows);
  document.getElementById("summary").textContent = result.summary;
}
// フォームの送信とpywebviewの準備完了を受け取る --- (※8)
let isReady = false;
askForm.addEventListener("submit", (e) => {
  e.preventDefault();
  if (!isReady || askBtn.disabled) return;
  onAsk();
});
window.addEventListener("pywebviewready", () => {
  openBtn.addEventListener("click", onOpen);
  isReady = true;
});
