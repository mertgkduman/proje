"use strict";
for (const control of document.querySelectorAll(".js")) control.hidden = false;

const statusLine = document.querySelector("#durum");
const search = document.querySelector("#ara");
const domain = document.querySelector("#tur");
const options = [...document.querySelectorAll('input[name="parti"]')];
const cards = [...document.querySelectorAll("[data-party]")];
const searchable = [...document.querySelectorAll("[data-search]")];

function normalize(text) {
  return text.toLocaleLowerCase("tr").normalize("NFD").replace(/\p{M}/gu, "").replaceAll("ı", "i");
}

function filterList() {
  const terms = normalize(search.value.trim()).split(/\s+/);
  let total = 0;
  for (const item of searchable) {
    const words = normalize(item.dataset.search);
    item.hidden = !terms.every(term => words.includes(term)) ||
      (domain && domain.value && domain.value !== item.dataset.domain);
    if (!item.hidden) total++;
  }
  const noun = domain ? "konu" : "parti";
  statusLine.textContent = total ? total + " " + noun + " gösteriliyor." :
    "Eşleşme bulunamadı. Aramayı veya filtreyi değiştirin.";
}

function selectedParties() {
  return options.filter(input => input.checked).map(input => input.value);
}

function applyParties() {
  const chosen = selectedParties();
  const selection = document.querySelector("#secili");
  if (selection) {
    const names = options.filter(input => input.checked).map(input => input.parentElement.textContent.trim());
    selection.textContent = names.length ? names.join(" · ") : "Tümü";
  }
  for (const card of cards) card.hidden = chosen.length > 0 && !chosen.includes(card.dataset.party);
  document.querySelector(".results")?.classList.toggle("paired", chosen.length === 2);
  document.querySelector("#sifirla").disabled = chosen.length === 0;
  for (const anchor of document.querySelectorAll("[data-topic],[data-index]")) {
    const url = new URL(anchor.href);
    url.searchParams.delete("parti");
    for (const id of chosen) url.searchParams.append("parti", id);
    anchor.href = url.href;
  }
  if (cards.length) statusLine.textContent = (chosen.length || cards.length) + " parti gösteriliyor.";
}

function update() {
  const url = new URL(location.href);
  url.search = "";
  for (const id of selectedParties()) url.searchParams.append("parti", id);
  if (search?.value) url.searchParams.set("ara", search.value);
  if (domain?.value) url.searchParams.set("tur", domain.value);
  history.replaceState(null, "", url);
  if (options.length) applyParties();
  if (search) filterList();
}

function restore() {
  const params = new URLSearchParams(location.search);
  for (const input of options) input.checked = params.getAll("parti").includes(input.value);
  if (search) search.value = params.get("ara") || "";
  if (domain) domain.value = params.get("tur") || "";
  if (options.length) applyParties();
  if (search) filterList();
}
for (const input of options) input.addEventListener("change", update);
document.querySelector("#sifirla")?.addEventListener("click", () => {
  for (const input of options) input.checked = false;
  update();
});
search?.addEventListener("input", update);
domain?.addEventListener("change", update);
addEventListener("pageshow", restore);
addEventListener("popstate", restore);
restore();
