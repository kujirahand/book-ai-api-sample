// 画面の部品を取得する
const logEl = document.getElementById("log");
const portraitEl = document.getElementById("portrait");
const talkForm = document.getElementById("talkForm");
const messageEl = document.getElementById("message");
const talkBtn = document.getElementById("talkBtn");
const npcBtns = document.querySelectorAll(".npcBtn");
const actBtns = document.querySelectorAll(".actBtn");

// 選択中のNPC
let currentNpc = "ミナ";

// 場所ごとの風景画像(事前に生成して同梱した静止画)
const SCENES = {
  "村の広場": "img/scene-village.jpg",
  "森": "img/scene-forest.jpg",
  "洞窟": "img/scene-cave.jpg",
};

// 行動ボタンと、押したときに表示する場所の対応
const ACTION_SCENES = {
  "怪しい洞窟を調べる": "洞窟",
  "森を探索する": "森",
};

// NPCごとの肖像
const PORTRAITS = {
  "ミナ": "img/npc-mina.jpg",
  "ゴルド": "img/npc-goldo.jpg",
  "トム": "img/npc-tom.jpg",
};

// 風景画像を切り替える
function showScene(place) {
  document.getElementById("sceneImg").src = SCENES[place];
}

// 状態バーの表示を更新する
function showState(state) {
  document.getElementById("loc").textContent = state.location;
  document.getElementById("hp").textContent =
    state.hp + " / " + state.max_hp;
  document.getElementById("gold").textContent = state.gold + "G";
  document.getElementById("items").textContent =
    state.items.length ? state.items.join("、") : "なし";
}

// ログに発言を追加する(textContentなので安全)
function addLog(text, className) {
  const p = document.createElement("p");
  p.textContent = text;
  p.className = className || "";
  logEl.appendChild(p);
  logEl.scrollTop = logEl.scrollHeight;
  return p;
}

// ボタンの有効・無効をまとめて切り替える
function setBusy(busy) {
  talkBtn.disabled = busy;
  actBtns.forEach((b) => (b.disabled = busy));
}

// NPCを選択したとき(村の広場へ戻り肖像と会話欄を表示する)
function onSelectNpc(btn) {
  currentNpc = btn.dataset.npc;
  npcBtns.forEach((b) => b.classList.remove("selected"));
  btn.classList.add("selected");
  // 選択したNPCの肖像を表示し、風景と場所を村に戻す
  portraitEl.src = PORTRAITS[currentNpc];
  portraitEl.style.display = "";
  talkForm.style.display = "";
  showScene("村の広場");
  document.getElementById("loc").textContent = "村の広場";
  addLog(currentNpc + "の前に立った。", "system");
}

// 話すボタンが押されたとき
async function onTalk() {
  if (talkBtn.disabled) return;
  const message = messageEl.value.trim();
  if (!message) return;
  messageEl.value = "";
  addLog("あなた: " + message, "player");
  setBusy(true);
  const waiting = addLog(currentNpc + "は考え中...", "system");
  const result = await window.pywebview.api.talk(currentNpc, message);
  waiting.remove();
  if (result.ok) {
    addLog(currentNpc + ": " + result.reply);
    showState(result.state);
  } else {
    addLog("エラー: " + result.error, "system");
  }
  setBusy(false);
}

// 行動ボタンが押されたとき(村を離れるためNPC肖像と会話欄を隠す)
async function onAct(btn) {
  setBusy(true);
  // 探索中は村のNPCを非表示にし、行動に合わせて風景を切り替える
  portraitEl.style.display = "none";
  talkForm.style.display = "none";
  npcBtns.forEach((b) => b.classList.remove("selected"));
  showScene(ACTION_SCENES[btn.dataset.action]);
  addLog("行動: " + btn.dataset.action, "player");
  const waiting = addLog("何かが起ころうとしている...", "system");
  const result = await window.pywebview.api.act(btn.dataset.action);
  waiting.remove();
  if (result.ok) {
    addLog(result.text);
    addLog("結果: " + result.effect, "system");
    showState(result.state);
  } else {
    addLog("エラー: " + result.error, "system");
  }
  setBusy(false);
}

// pywebviewの準備ができたら初期状態を取得する
window.addEventListener("pywebviewready", async () => {
  showState(await window.pywebview.api.get_state());
  addLog("冒険が始まった。村人に話しかけてみよう。", "system");
  npcBtns.forEach((b) => b.addEventListener("click", () => onSelectNpc(b)));
  actBtns.forEach((b) => b.addEventListener("click", () => onAct(b)));
  isReady = true;
});

// formの送信で話す(日本語入力の変換確定Enterでは送信されない)
// 準備ができる前に送信されるとページが再読み込みされてしまうため、
// 送信自体は最初から受け止めて、準備が終わるまでは何もしない
let isReady = false;
talkForm.addEventListener("submit", (e) => {
  e.preventDefault();
  if (!isReady) return;
  onTalk();
});
