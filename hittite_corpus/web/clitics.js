"use strict";
// The panel for one enclitic. A leaf is a choice; a group ticks all its leaves. Names match clitics.py.
const CL = {
 ru:{ANY:"любая энклитика",WACK:"Ваккернагелевские",PART:"Союз и частицы",OBP:"Локальные частицы",PPRO:"Местоимения",OBJ:"все объектные",NONW:"Не ваккернагелевские",POSS:"Притяжательные",
  "PPRO:NOM":"подлежащее","PPRO:ACC":"прямой объект","PPRO:DAT":"косвенный объект",CNJctr:"=(m)a",QUOT:"=wa(r)",REFL:"=za",IRR:"=man",CNJadd:"=(y)a «и»",FOC:"=pat",CNJdisj:"=(k)ku",
  rows:["1 ед.","2 ед.","3 ед. общ.","3 ед. ср.","1 мн.","2 мн.","3 мн. общ.","3 мн. ср."],poss:["мой","твой","его, её","наш","ваш","их"]},
 en:{ANY:"any enclitic",WACK:"Wackernagel",PART:"Conjunction and particles",OBP:"Local particles",PPRO:"Pronouns",OBJ:"all objects",NONW:"Not Wackernagel",POSS:"Possessives",
  "PPRO:NOM":"subject","PPRO:ACC":"direct object","PPRO:DAT":"indirect object",CNJctr:"=(m)a",QUOT:"=wa(r)",REFL:"=za",IRR:"=man",CNJadd:"=(y)a ‘and’",FOC:"=pat",CNJdisj:"=(k)ku",
  rows:["1 sg.","2 sg.","3 sg. c.","3 sg. n.","1 pl.","2 pl.","3 pl. c.","3 pl. n."],poss:["my","your (sg.)","his, her","our","your (pl.)","their"]}};
const CL_OBP = {OBPk:"=kkan",OBPs:"=ššan",OBPst:"=(a)šta",OBPp:"=(a)pa",OBPn:"=(a)n"};
const CL_PRON = [["1SG","","=mu","=mu"],["2SG","","=tta","=tta"],["3SG.C","=aš","=an","=šši"],["3SG.N","=at","=at",null],
 ["1PL","","=nnaš","=nnaš"],["2PL","","=šmaš","=šmaš"],["3PL.C","=e, =at","=uš, =aš","=šmaš"],["3PL.N","=e, =at","=e, =at",null]];
const CL_POSS = ["1SG","2SG","3SG","1PL","2PL","3PL"];

// leaf -> [groups, form]
const CL_LEAVES = {};
for (const k of ["CNJctr", "QUOT", "REFL", "IRR"]) CL_LEAVES[k] = [["WACK", "PART"]];
for (const k in CL_OBP) CL_LEAVES[k] = [["WACK", "OBP"], CL_OBP[k]];
for (const [p, ...forms] of CL_PRON) ["NOM", "ACC", "DAT"].forEach((c, j) => {
  if (forms[j]) CL_LEAVES[`PPRO:${c === "DAT" ? p.slice(0, 3) : p}.${c}`] = [["WACK", "PPRO", "PPRO:" + c, ...(c === "NOM" ? [] : ["OBJ"])], forms[j], p];
});
for (const k of ["CNJadd", "FOC", "CNJdisj"]) CL_LEAVES[k] = [["NONW"]];
CL_POSS.forEach(p => { CL_LEAVES["POSS:" + p] = [["NONW", "POSS"]]; });
// groups the server knows, the largest first; the others are only a way to tick
const CL_SEND = ["WACK", "PPRO", "PPRO:NOM", "PPRO:ACC", "PPRO:DAT", "OBP", "POSS"];
const inGroup = g => Object.keys(CL_LEAVES).filter(k => CL_LEAVES[k][0].includes(g));

// ticked leaves -> the shortest list of groups and leaves
function cliticChoice(leaves, groups = CL_SEND) {
  if (leaves.includes("ANY")) return ["ANY"];
  let rest = [...leaves];
  const out = [];
  for (const g of groups) {
    const all = inGroup(g);
    if (all.some(k => rest.includes(k)) && all.every(k => leaves.includes(k))) {
      out.push(g);
      rest = rest.filter(k => !all.includes(k));
    }
  }
  return [...out, ...rest];
}
function cliticText(leaves, lang, empty) {
  const c = CL[lang];
  return cliticChoice(leaves, ["WACK", "PPRO", "OBJ", "PPRO:NOM", "PPRO:ACC", "PPRO:DAT", "OBP", "POSS"]).map(k => {
    if (k === "OBJ") return c.PPRO.toLowerCase() + ": " + c.OBJ;
    if (/^PPRO:(NOM|ACC|DAT)$/.test(k)) return c.PPRO.toLowerCase() + ": " + c[k];
    if (c[k]) return k in CL_LEAVES || k === "ANY" ? c[k] : c[k].toLowerCase();
    if (k.startsWith("POSS:")) return c.poss[CL_POSS.indexOf(k.slice(5))];
    const [, form, p] = CL_LEAVES[k];
    return k.startsWith("PPRO:") ? `${form} (${k.slice(5)})` : form;
  }).join(", ") || empty;
}
function cliticPanel(leaves, lang) {
  const c = CL[lang];
  const leaf = (k, text) => `<label><input type="checkbox" value="${k}" ${leaves.includes(k) || leaves.includes("ANY") ? "checked" : ""}> ${text}</label>`;
  const group = (g, cls = "") => `<label class="${cls}"><input type="checkbox" data-g="${g}"> ${c[g]}</label>`;
  const line = (g, items) => `<div class="cl-line">${group(g, "cl-sub")}<span class="cl-items">${items}</span></div>`;
  return leaf("ANY", c.ANY) +
    `<section>${group("WACK", "cl-head")}` +
    line("PART", ["CNJctr", "QUOT", "REFL", "IRR"].map(k => leaf(k, c[k])).join("")) +
    line("OBP", Object.keys(CL_OBP).map(k => leaf(k, CL_OBP[k])).join("")) +
    line("PPRO", group("OBJ")) +
    `<table><tr><th></th>${["NOM", "ACC", "DAT"].map(x => `<th>${group("PPRO:" + x)}</th>`).join("")}</tr>` +
    CL_PRON.map(([p, ...f], i) => `<tr><th>${c.rows[i]}</th>` + f.map((form, j) => form === null ? "" :
      `<td${j === 2 && p.endsWith(".C") ? ' rowspan="2"' : ""}>${form ? leaf(`PPRO:${j === 2 ? p.slice(0, 3) : p}.${["NOM", "ACC", "DAT"][j]}`, form) : ""}</td>`).join("") + "</tr>").join("") + "</table></section>" +
    `<section>${group("NONW", "cl-head")}<div class="cl-items">${["CNJadd", "FOC", "CNJdisj"].map(k => leaf(k, c[k])).join("")}</div>` +
    line("POSS", CL_POSS.map((p, i) => leaf("POSS:" + p, c.poss[i])).join("")) + "</section>";
}
const cliticLeaves = box => [...box.querySelectorAll("input[value]:checked")].map(x => x.value).filter(v => v === "ANY" || v in CL_LEAVES);
// "any enclitic" is all of them: it ticks every leaf, and all the leaves tick it
function cliticAny(box, clicked) {
  const any = box.querySelector('input[value="ANY"]'), leaves = [...box.querySelectorAll("input[value]")].filter(x => x.value in CL_LEAVES);
  if (clicked) leaves.forEach(x => { x.checked = any.checked; });
  else any.checked = leaves.every(x => x.checked);
}
// a group is ticked if all its leaves are, and half-ticked if some are
function cliticGroups(box) {
  const on = cliticLeaves(box);
  box.querySelectorAll("[data-g]").forEach(x => {
    const all = inGroup(x.dataset.g), n = all.filter(k => on.includes(k)).length;
    x.checked = n === all.length;
    x.indeterminate = n > 0 && n < all.length;
  });
}
