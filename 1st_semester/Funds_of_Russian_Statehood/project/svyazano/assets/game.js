"use strict";

const board = document.querySelector("#board");
const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));

for (const opener of all("[data-modal]")) {
    opener.addEventListener("click", () => {
        const modal = document.getElementById(opener.dataset.modal);
        modal.showModal();
        modal.scrollTop = 0;
    });
}
for (const close of all("[data-close]")) {
    close.addEventListener("click", () => close.closest("dialog").close());
}
for (const modal of all("dialog")) {
    modal.addEventListener("click", event => {
        if (event.target !== modal) return;
        const b = modal.getBoundingClientRect();
        if (event.clientX < b.left || event.clientX > b.right ||
            event.clientY < b.top || event.clientY > b.bottom) modal.close();
    });
}

function updatePanel(panel) {
    const target = panel.querySelector("[data-target]");
    const path = panel.querySelector("[data-path]");
    if (path) {
        const science = panel.querySelector('.tabs input:checked').value === "phd";
        panel.querySelector(".paper").hidden = !science;
        panel.querySelector(".work").hidden = science;
        path.value = science ? path.dataset.science : panel.querySelector("[data-work]").value;
    }
    const selected = (target || path).value;
    for (const info of all("[data-goal]", panel)) {
        info.hidden = info.dataset.goal !== selected;
        if (info.hidden) info.querySelector("details").open = false;
    }
}
for (const panel of all(".config, .fork")) {
    panel.addEventListener("change", () => updatePanel(panel));
    updatePanel(panel);
}

const names = all("input[name^=name]");
function validateNames() {
    const used = new Set();
    for (const item of names) {
        const value = item.value.trim().replace(/\s+/gu, " ").toLocaleLowerCase("ru");
        item.setCustomValidity(!value ? "Укажите название." : used.has(value) ?
            "У каждой группы должно быть своё название." : "");
        used.add(value);
    }
}
for (const item of names) item.addEventListener("input", validateNames);
const seed = document.querySelector("#seed");
if (seed) {
    document.getElementById("shuffle").addEventListener("click", () => {
        seed.value = String(100000 + Math.floor(Math.random() * 900000));
    });
    seed.addEventListener("invalid", () => {seed.closest("details").open = true;});
    seed.addEventListener("input", () => {seed.value = seed.value.replace(/\D/g,"");});
}

const gift = document.getElementById("gift");
if (gift) {
    const showGift = () => {
        const selected = board.querySelector('input[name="action"]:checked');
        gift.textContent = selected ? selected.dataset.stat + " +1" : "";
    };
    board.addEventListener("change", showGift);
    showGift();
}
board.addEventListener("submit", () => {
    // Поля сохраняются в запросе до смены страницы.
    for (const p of all(".fork")) updatePanel(p);
    if (gift) board.classList.add("covered");
});
window.addEventListener("pageshow", event => {
    if (event.persisted) location.reload();
});

const resume = document.getElementById("resume");
if (resume) {
    const picker = document.getElementById("saved-file");
    const error = document.getElementById("file-error");
    document.getElementById("choose-file").addEventListener("click", () => {
        error.textContent = "";
        picker.value = "";
        picker.click();
    });
    picker.addEventListener("change", async () => {
        const file = picker.files[0];
        if (!file) return;
        try {
            if (file.size > 16384) throw new Error();
            const value = JSON.stringify(JSON.parse(await file.text()));
            if (encodeURIComponent(value).length > 7400) throw new Error();
            resume.elements.saved.value = value;
            resume.requestSubmit();
        } catch {
            error.textContent = "Выберите JSON-файл с сохранённой партией.";
        }
    });
}
