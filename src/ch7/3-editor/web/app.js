// idを指定して画面の部品を取得する --- (※1)
const $ = (id) => document.getElementById(id);
const messageEl = $("message");
const rewriteBtn = $("rewriteBtn");

// 編集中のファイルとフォルダの状態 --- (※2)
let docs = [];               // 編集中のファイルの一覧
let current = null;          // いま画面に表示しているファイル
let folder = null;           // 開いているフォルダ
const openDirs = new Set();  // 展開しているフォルダのパス
let treeCount = 0;           // ファイルビューを描き直した回数
let hasUnsaved = false;      // 未保存のファイルが1つでもあるかどうか

// 未保存の変更があるかどうかを調べる --- (※3)
function isDirty(doc) {
  return doc.el.value !== doc.savedText;
}

// ファイルを編集中の一覧に加えて表示する --- (※4)
function addDoc(path, name, text) {
  // ファイルごとに専用のtextareaを用意する
  const el = document.createElement("textarea");
  el.spellcheck = false;
  el.setAttribute("aria-label", name);
  el.value = text;
  $("pages").appendChild(el);
  el.setSelectionRange(0, 0);
  el.addEventListener("input", refresh);
  const doc = { path, name, el, savedText: el.value };
  // 何も書いていない新規の文書は残さずに入れ替える
  if (path && current && !current.path && current.el.value === "") {
    removeDoc(current);
  }
  docs.push(doc);
  showDoc(doc);
}

// 編集中の一覧からファイルを取り除く
function removeDoc(doc) {
  doc.el.remove();
  docs = docs.filter((d) => d !== doc);
}

// 指定したファイルに表示を切り替える --- (※5)
function showDoc(doc) {
  current = doc;
  for (const d of docs) {
    d.el.classList.toggle("active", d === doc);
  }
  // 前に見ていた位置を保つためスクロールさせずに入力できるようにする
  doc.el.focus({ preventScroll: true });
  refresh();
}

// ファイルを閉じる --- (※6)
function closeDoc(doc) {
  if (isDirty(doc) &&
      !confirm(doc.name + "の未保存の変更を破棄して閉じますか？")) {
    return;
  }
  removeDoc(doc);
  if (docs.length === 0) {
    addDoc("", "新規ファイル", "");
  } else {
    showDoc(doc === current ? docs[docs.length - 1] : current);
  }
}

// ファイルビューの1行分の部品を作る --- (※7)
function makeRow(name, icon, onClick) {
  const row = document.createElement("div");
  row.className = "row";
  const btn = document.createElement("button");
  btn.className = "item";
  btn.title = name;
  btn.innerHTML = `<svg><use href="#${icon}"/></svg>`;
  // 拡張子をクラス名にしてアイコンの色を変える
  if (icon === "i-file" && /\.\w+$/.test(name)) {
    btn.firstChild.classList.add(name.split(".").pop().toLowerCase());
  }
  // ファイル名はHTMLとして解釈されないように文字として入れる
  const label = document.createElement("span");
  label.className = "name";
  label.textContent = name;
  btn.appendChild(label);
  btn.addEventListener("click", onClick);
  row.appendChild(btn);
  return row;
}

// 編集中の一覧を描き直す --- (※8)
function renderDocs() {
  $("docList").replaceChildren(...docs.map((doc) => {
    const row = makeRow(doc.name, "i-file", () => showDoc(doc));
    row.classList.toggle("active", doc === current);
    row.classList.toggle("dirty", isDirty(doc));
    const close = document.createElement("button");
    close.className = "close";
    close.title = doc.name + "を閉じる";
    close.innerHTML = '<svg><use href="#i-close"/></svg>';
    close.addEventListener("click", () => closeDoc(doc));
    row.appendChild(close);
    return row;
  }));
}

// フォルダの中身を1階層ずつ読み込んで部品にする --- (※9)
async function makeTree(path, depth) {
  const result = await window.pywebview.api.list_folder(path);
  if (!result.ok) {
    messageEl.textContent = result.error;
    return [];
  }
  const rows = [];
  for (const item of result.items) {
    const icon = item.is_dir ? "i-folder" : "i-file";
    const row = makeRow(item.name, icon, () => onItem(item));
    const btn = row.firstChild;
    // 深い階層ほど右にずらして表示する
    btn.style.paddingLeft = 8 + depth * 14 + (item.is_dir ? 0 : 18) + "px";
    row.dataset.path = item.path;
    rows.push(row);
    if (!item.is_dir) continue;
    const isOpen = openDirs.has(item.path);
    btn.setAttribute("aria-expanded", isOpen);
    btn.insertAdjacentHTML("afterbegin",
      `<svg class="chevron ${isOpen ? "open" : ""}">` +
      '<use href="#i-chevron"/></svg>');
    // 展開しているフォルダは中身も読み込む
    if (isOpen) rows.push(...await makeTree(item.path, depth + 1));
  }
  return rows;
}

// フォルダのファイルビューを描き直す --- (※10)
async function renderTree() {
  if (!folder) return;
  treeCount += 1;
  const count = treeCount;
  const rows = await makeTree(folder.path, 0);
  // 読み込み中に次の描き直しが始まっていたら古い結果は捨てる
  if (count !== treeCount) return;
  $("folderName").textContent = folder.name;
  $("tree").replaceChildren(...rows);
  markActive();
}

// ファイルビューで表示中のファイルに色を付ける
function markActive() {
  for (const row of $("tree").querySelectorAll(".row")) {
    row.classList.toggle("active", row.dataset.path === current.path);
  }
}

// ファイルビューの項目がクリックされたとき --- (※11)
async function onItem(item) {
  if (item.is_dir) {
    // 展開していれば閉じ、閉じていれば展開する
    if (!openDirs.delete(item.path)) openDirs.add(item.path);
    await renderTree();
    return;
  }
  // 編集中のファイルなら読み直さずに表示だけ切り替える
  const doc = docs.find((d) => d.path === item.path);
  if (doc) {
    showDoc(doc);
    return;
  }
  openResult(await window.pywebview.api.read_file(item.path));
}

// Pythonが読み込んだファイルを画面に表示する --- (※12)
function openResult(result) {
  if (!result.ok) {
    messageEl.textContent = result.error;
    return;
  }
  const doc = docs.find((d) => d.path === result.path);
  if (doc) {
    showDoc(doc);
  } else {
    addDoc(result.path, result.name, result.text);
  }
  messageEl.textContent = "開きました";
}

// 「フォルダ」ボタンが押されたとき --- (※13)
async function onFolder() {
  const result = await window.pywebview.api.open_folder();
  if (!result.ok) {
    messageEl.textContent = result.error;
    return;
  }
  folder = result;
  openDirs.clear();
  await renderTree();
}

// 「保存」ボタンが押されたとき --- (※14)
async function onSave() {
  // 保存を待つ間に切り替えられてもよいように対象を覚えておく
  const doc = current;
  const text = doc.el.value;
  const result = await window.pywebview.api.save_file(doc.path, text);
  if (!result.ok) {
    messageEl.textContent = result.error;
    return;
  }
  // 同じファイルを別に開いていたら保存した方だけを残す
  const other = docs.find((d) => d !== doc && d.path === result.path);
  if (other) removeDoc(other);
  if (other === current) showDoc(doc);
  const isNew = doc.path === "";
  doc.path = result.path;
  doc.name = result.name;
  doc.savedText = text;
  refresh();
  messageEl.textContent = "保存しました";
  // 新しいファイルが増えたのでファイルビューも更新する
  if (isNew) await renderTree();
}

// 未保存の印やカーソルの位置など画面の表示を更新する --- (※15)
function refresh() {
  $("fileName").textContent = current.name;
  $("fileName").title = current.path;
  $("dirty").textContent = isDirty(current) ? "● 未保存" : "";
  renderDocs();
  markActive();
  updatePosition();
  // 未保存のファイルがあれば閉じる前に確認するようPythonに伝える
  const flag = docs.some(isDirty);
  if (flag !== hasUnsaved) {
    hasUnsaved = flag;
    window.pywebview.api.set_unsaved(flag);
  }
}

// カーソルの位置とAIリライトの対象を表示する --- (※16)
function updatePosition() {
  const el = current.el;
  const lines = el.value.slice(0, el.selectionStart).split("\n");
  const col = lines[lines.length - 1].length + 1;
  $("position").textContent = lines.length + "行 " + col + "列";
  // 絵文字も1文字と数えるように配列に分けてから数える
  const part = el.value.slice(el.selectionStart, el.selectionEnd);
  $("target").textContent = part
    ? "選択した" + [...part].length + "文字を書き直します"
    : "文章全体を書き直します";
}

// 指定した位置の文字が見えるように画面をスクロールする
function scrollToIndex(index) {
  const el = current.el;
  // 見えない複製に手前の文章だけを入れて高さを測る
  const copy = el.cloneNode();
  copy.style.cssText = "visibility:hidden; height:0; inset:auto";
  copy.style.width = el.offsetWidth + "px";
  copy.value = el.value.slice(0, index);
  $("pages").appendChild(copy);
  const y = copy.scrollHeight;
  copy.remove();
  // 見つかった行が画面の中央あたりに来るようにする
  el.scrollTop = y - el.clientHeight / 2;
}

// 検索欄でEnterキーか虫めがねが押されたとき --- (※17)
async function onFind() {
  const doc = current;
  // 選択範囲の終わりから探すので2回目以降は次の一致に進む
  const result = await window.pywebview.api.find(
    doc.el.value, $("keyword").value, doc.el.selectionEnd);
  if (doc !== current) return;
  if (!result.found) {
    messageEl.textContent = "見つかりませんでした";
    return;
  }
  doc.el.focus();
  doc.el.setSelectionRange(result.start, result.end);
  scrollToIndex(result.start);
  updatePosition();
  messageEl.textContent = result.line + "行目で見つかりました";
}

// 「AIリライト」ボタンが押されたとき --- (※18)
async function onRewrite() {
  const doc = current;
  // 処理中は二重に押されたり書き換えられたりしないようにする
  rewriteBtn.disabled = true;
  doc.el.readOnly = true;
  messageEl.textContent = "AIがリライトしています…";
  // 選択していなければ開始と終了が同じ位置になり全文が対象になる
  const result = await window.pywebview.api.rewrite(
    doc.el.value, doc.el.selectionStart, doc.el.selectionEnd,
    $("rewriteStyle").value);
  rewriteBtn.disabled = false;
  doc.el.readOnly = false;
  if (!result.ok) {
    messageEl.textContent = result.error;
    return;
  }
  // 書き直した文章で置き換えて選択状態にする --- (※19)
  doc.el.setRangeText(result.text, result.start, result.end, "select");
  if (doc === current) doc.el.focus();
  refresh();
  messageEl.textContent = doc.name + "をAIがリライトしました";
}

// カーソルの移動や文字の選択を見張る --- (※20)
document.addEventListener("selectionchange", updatePosition);
$("pages").addEventListener("keyup", updatePosition);
$("pages").addEventListener("mouseup", updatePosition);

// Ctrl+S（MacはCommand+S）で保存しフォームの送信で検索する --- (※21)
document.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "s") {
    e.preventDefault();
    if (!$("saveBtn").disabled) onSave();
  }
});
$("findForm").addEventListener("submit", (e) => {
  e.preventDefault();
  if (!$("findBtn").disabled) onFind();
});

// 最初は空の新規ファイルを表示しておく --- (※22)
addDoc("", "新規ファイル", "");

// pywebviewの準備ができてからボタンを有効にする --- (※23)
window.addEventListener("pywebviewready", () => {
  const actions = {
    newBtn: () => addDoc("", "新規ファイル", ""),
    openBtn: async () =>
      openResult(await window.pywebview.api.open_file()),
    folderBtn: onFolder,
    saveBtn: onSave,
    rewriteBtn: onRewrite,
  };
  for (const [id, action] of Object.entries(actions)) {
    $(id).disabled = false;
    $(id).addEventListener("click", action);
  }
  $("findBtn").disabled = false;
});
