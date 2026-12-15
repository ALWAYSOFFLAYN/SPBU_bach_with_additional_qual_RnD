"use strict";
// Подсказки интерфейса. Итоги и правила вычисляются в Python.
window.addEventListener("pageshow", event => {
  if (event.persisted) window.location.reload();
});
for (const opener of document.querySelectorAll("[data-modal]")) {
  opener.addEventListener("click", () => {
    const panel = document.getElementById(opener.dataset.modal);
    panel.showModal();
    panel.scrollTop = 0;
  });
}
for (const el of document.querySelectorAll("[data-close]")) {
  el.addEventListener("click", () => el.closest("dialog").close());
}
for (const panel of document.querySelectorAll("dialog")) {
  panel.addEventListener("click", event => {
    if (event.target !== panel) return;
    const rect = panel.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) panel.close();
  });
}
const board = document.querySelector("#board");
const configs = [...document.querySelectorAll(".config")];
function uniqueNames() {
  const names = configs.map(c => c.querySelector("input"));
  const values = names.map(el => el.value.trim().replace(/\s+/g," ").toLocaleLowerCase("ru"));
  names.forEach((el,i) => {
    const duplicate = values.indexOf(values[i]) !== i;
    el.setCustomValidity(!values[i] ? "Укажите название." :
      duplicate ? "Группам нужны разные названия." : "");
  });
}
for (const item of configs) {
  const menu = item.querySelector("select[name^=goal]");
  function updateGoal() {
    for (const note of item.querySelectorAll("[data-goal]")) {
      note.hidden = note.dataset.goal !== menu.value;
    }
  }
  menu.addEventListener("change", updateGoal);
  item.querySelector("input").addEventListener("input",uniqueNames);
  updateGoal();
}
uniqueNames();
const shuffle = document.getElementById("shuffle");
if (shuffle) shuffle.addEventListener("click", () => {
  const draw = new Uint32Array(1);
  window.crypto.getRandomValues(draw);
  document.getElementById("seed").value = String(100000 + draw[0] % 900000);
});
const gift = document.getElementById("gift");
if (gift) {
  const phrase = ["к знаниям", "к опыту", "к связям"];
  const update = () => {
    const action = board.querySelector('input[name="action"]:checked');
    const to = board.querySelector('input[name="to"]:checked');
    if (!action) return;
    const recipient = to ? 'Группа «' + to.closest("label").querySelector(".opt-title").textContent.trim() + '»' : 'Выбранная группа';
    gift.textContent = recipient + ' получит +1 ' + phrase[Number(action.value)] + '. Ваши ресурсы сохранятся.';
  };
  board.addEventListener("change", update);
  board.addEventListener("submit", () => {
    // Полупрозрачную форму нельзя читать при передаче экрана.
    board.classList.add("covered");
  });
}

