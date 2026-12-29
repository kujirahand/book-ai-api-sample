// 画面の部品を取得する
const openBtn = document.getElementById("openBtn");
const diagBtn = document.getElementById("diagBtn");
const statusEl = document.getElementById("status");
// 表示中のグラフ(作り直すときに破棄する)
let statusChart = null;
let hourlyChart = null;
// 状態表示を更新する
function setStatus(text) {
  statusEl.textContent = text;
}
// 概要を描画する(textContentなので安全)
function showOverview(analysis) {
  const box = document.getElementById("overview");
  box.textContent = "";
  const groups = analysis.status_groups;
  const items = [
    ["総アクセス数", analysis.total],
    ["正常(2xx)", groups["2xx"]],
    ["404エラー", analysis.not_found.reduce((s, p) => s + p[1], 0)],
    ["サーバーエラー(5xx)", groups["5xx"]],
  ];
  for (const [label, value] of items) {
    const div = document.createElement("div");
    div.className = "stat";
    const num = document.createElement("b");
    num.textContent = value;
    div.append(num, label);
    box.appendChild(div);
  }
}
// 2つのグラフを描画する(既存のグラフは破棄する)
function showCharts(analysis) {
  if (statusChart) statusChart.destroy();
  if (hourlyChart) hourlyChart.destroy();
  const groups = analysis.status_groups;
  statusChart = new Chart(document.getElementById("statusChart"), {
    type: "pie",
    data: {
      labels: Object.keys(groups),
      datasets: [{ data: Object.values(groups) }],
    },
    options: { maintainAspectRatio: false },
  });
  hourlyChart = new Chart(document.getElementById("hourlyChart"), {
    type: "line",
    data: {
      labels: Object.keys(analysis.hourly).map((h) => h + "時"),
      datasets: [{ label: "アクセス数", data: Object.values(analysis.hourly) }],
    },
    options: { maintainAspectRatio: false },
  });
}
// URLランキングの表を描画する
function showTopPaths(pairs) {
  const table = document.getElementById("topPaths");
  table.textContent = "";
  const head = table.insertRow();
  for (const name of ["URL", "アクセス数"]) {
    const th = document.createElement("th");
    th.textContent = name;
    head.appendChild(th);
  }
  for (const [path, count] of pairs) {
    const tr = table.insertRow();
    tr.insertCell().textContent = path;
    tr.insertCell().textContent = count;
  }
}
// ログファイルを開くボタンが押されたとき
async function onOpen() {
  const result = await window.pywebview.api.load_log();
  if (!result.ok) { setStatus(result.error); return; }
  setStatus("");
  document.getElementById("fileName").textContent = result.name;
  showOverview(result.analysis);
  showCharts(result.analysis);
  showTopPaths(result.analysis.top_paths);
  document.getElementById("report").textContent = "";
}
// 診断ボタンが押されたとき
async function onDiagnose() {
  diagBtn.disabled = true;
  setStatus("AIが診断中...");
  const result = await window.pywebview.api.diagnose();
  diagBtn.disabled = false;
  if (!result.ok) { setStatus("エラー: " + result.error); return; }
  setStatus("");
  document.getElementById("report").textContent = result.report;
}
// pywebviewの準備ができたらボタンを有効にする
window.addEventListener("pywebviewready", () => {
  openBtn.addEventListener("click", onOpen);
  diagBtn.addEventListener("click", onDiagnose);
});
