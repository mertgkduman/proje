"use strict";
// Keep the archived report HTML intact. Add reading-guide links to its web view.
for (const panel of document.querySelectorAll('[role="tabpanel"]')) {
  const title = panel.querySelector(".panel-title");
  if (!title) continue;
  const nav = document.createElement("nav");
  nav.className = "section-links";
  nav.setAttribute("aria-label", "Okuma rehberi");
  const overview = document.createElement("a");
  overview.href = "../../";
  overview.textContent = "← Parti kartları";
  const compare = document.createElement("a");
  const url = new URL("../../karsilastirma/", location.href);
  const party = panel.id.startsWith("party-") && panel.id.slice(6);
  if (party) url.searchParams.set("parti", party);
  compare.href = url.href;
  compare.textContent = party ? "Bu partiyi karşılaştır" : "Konuya göre karşılaştır";
  nav.append(overview, compare);
  title.after(nav);
}

const demProgram = document.querySelector("#party-dem-program > h3");
if (demProgram) {
  const context = document.createElement("a");
  context.href = "../../dem-belgeleri.html";
  context.textContent = "HDP programını ve DEM Parti’nin kongre kararlarını oku";
  demProgram.after(context);
}
