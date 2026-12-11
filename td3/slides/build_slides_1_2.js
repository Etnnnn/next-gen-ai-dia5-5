// TD 3, slides 1 and 2 (pair A). Every figure is read from slides-data.json,
// itself written by slides_data.py from the repository CSVs.
//
//   python td3/slides/slides_data.py
//   node td3/slides/build_slides_1_2.js      (needs the npm package pptxgenjs)
//
// Writes td3/slides/slides-1-2.pptx.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const DIR = __dirname;
const D = JSON.parse(fs.readFileSync(path.join(DIR, "slides-data.json"), "utf8"));
const OUT = path.join(DIR, "slides-1-2.pptx");

const THEME = {
  name: "DIA5-G5 TD3",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2933", lt1: "FFFFFF", dk2: "486581", lt2: "EEF2F6",
    accent1: "2F855A", // correct
    accent2: "C53030", // wrong value
    accent3: "D69E2E", // invalid SQL
    accent4: "9AA5B1", // not executed / abstention
    accent5: "334E68", accent6: "CBD2D9",
    hlink: "2B6CB0", folHlink: "553C9A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "TD 3 - slides 1 and 2 - DIA5-G5";
pres.author = "DIA5-G5";
// Plain hex colours (not theme colours), so the script needs nothing but pptxgenjs.
const C = { text1: HEX.dk1, text2: HEX.dk2, background1: HEX.lt1, background2: HEX.lt2,
  accent1: HEX.accent1, accent2: HEX.accent2, accent3: HEX.accent3, accent4: HEX.accent4,
  accent5: HEX.accent5, accent6: HEX.accent6 };

pres.defineSlideMaster({
  title: "TITLE_ONLY",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 12.33, h: 0.75,
        fontFace: THEME.headFontFace, fontSize: 28, bold: true, color: C.text1, align: "left", valign: "middle", margin: 0 },
      text: "" } },
    { text: { text: "DIA5-G5 · Next-Generation AI · TD 3, 11/12/2026",
      options: { x: 8.33, y: 7.1, w: 4.0, h: 0.3, fontSize: 10, color: C.text2, align: "right", margin: 0 } } },
  ],
  slideNumber: { x: 12.43, y: 7.1, w: 0.4, h: 0.3, fontSize: 10, color: "486581", align: "right" },
});

// ---------- shared grid geometry (same columns on both slides) ----------
const G = { x0: 0.5, labelW: 1.85, cellW: 0.28, gap: 0.03, groupGap: 0.16 };
G.cellsX = G.x0 + G.labelW;
function colX(i) {
  const c = D.order[i];
  let g = 0;
  for (let k = 0; k < D.families.length; k++) if (D.families[k].cases.includes(c)) g = k;
  return G.cellsX + i * (G.cellW + G.gap) + g * G.groupGap;
}
const gridEnd = colX(D.order.length - 1) + G.cellW;

function familyHeader(slide, y) {
  D.families.forEach((f) => {
    const i0 = D.order.indexOf(f.cases[0]);
    const i1 = D.order.indexOf(f.cases[f.cases.length - 1]);
    const x = colX(i0), w = colX(i1) + G.cellW - x;
    slide.addText(f.name, { x, y, w, h: 0.28, fontSize: 11, bold: true, color: C.text2,
      align: "center", margin: 0, isTextBox: true, objectName: `family ${f.name}` });
  });
  D.order.forEach((c, i) => slide.addText(c.slice(1), { x: colX(i) - 0.03, y: y + 0.3, w: G.cellW + 0.06, h: 0.25,
    fontSize: 10, color: C.text2, align: "center", margin: 0, isTextBox: true }));
}

const STYLE = {
  correct: { fill: C.accent1, glyph: "", label: "Correct" },
  incorrect: { fill: C.accent2, glyph: "x", label: "Wrong value" },
  wrong: { fill: C.accent2, glyph: "x", label: "Wrong consensus" },
  sql_invalid: { fill: C.accent3, glyph: "!", label: "Invalid SQL" },
  not_executed: { fill: C.accent4, glyph: "–", label: "Not executed (HTTP 429): not an error" },
  abstain: { fill: C.background2, glyph: "–", label: "Abstention (no k-majority)", line: true },
};

function cell(slide, x, y, h, kind, name) {
  const s = STYLE[kind];
  slide.addShape(pres.shapes.RECTANGLE, { x, y, w: G.cellW, h, fill: { color: s.fill },
    line: s.line ? { color: C.accent4, width: 0.75 } : { type: "none" }, objectName: name });
  if (s.glyph) slide.addText(s.glyph, { x, y, w: G.cellW, h, fontSize: 12, bold: true, margin: 0,
    color: kind === "abstain" ? C.text2 : C.background1, align: "center", valign: "middle", isTextBox: true });
}

function legend(slide, x, y, kinds) {
  kinds.forEach((k) => {
    const s = STYLE[k];
    slide.addShape(pres.shapes.RECTANGLE, { x, y: y + 0.05, w: 0.2, h: 0.2, fill: { color: s.fill },
      line: s.line ? { color: C.accent4, width: 0.75 } : { type: "none" } });
    const w = 0.25 + s.label.length * 0.075;
    slide.addText(s.label, { x: x + 0.27, y, w, h: 0.3, fontSize: 11, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
    x += 0.27 + w + 0.2;
  });
}

function footer(slide, text) {
  slide.addText(text, { x: 0.5, y: 6.95, w: 7.7, h: 0.45, fontSize: 10, color: C.text2, margin: 0,
    valign: "top", isTextBox: true, objectName: "sources" });
}

// ======================= Slide 1: the models compared =======================
{
  const s = pres.addSlide({ masterName: "TITLE_ONLY" });
  s.addText("The models compared: every failure is an age question", { placeholder: "title" });
  s.addText("TD 1 · 5 models × 20 questions = 100 cells · one run at temperature 0 on 21/10/2026 · real calls, merged in traces-td1.csv",
    { x: 0.5, y: 1.05, w: 12.33, h: 0.35, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });

  const top = 1.6;
  familyHeader(s, top);
  const rowH = 0.38, rowGap = 0.07, y0 = top + 0.62;
  s.addText("correct", { x: gridEnd + 0.1, y: top + 0.3, w: 0.8, h: 0.25, fontSize: 10, color: C.text2, margin: 0, isTextBox: true });
  D.grid.forEach((r, j) => {
    const y = y0 + j * (rowH + rowGap);
    s.addText(r.model, { x: G.x0, y, w: G.labelW - 0.1, h: rowH, fontSize: 12, bold: true, color: C.text1,
      margin: 0, valign: "middle", isTextBox: true });
    r.cells.forEach((k, i) => cell(s, colX(i), y, rowH, k, `${r.model} ${D.order[i]} ${k}`));
    s.addText(`${r.correct}/20`, { x: gridEnd + 0.1, y, w: 0.8, h: rowH, fontSize: 14, bold: true,
      color: r.correct === 20 ? C.accent1 : C.text1, margin: 0, valign: "middle", isTextBox: true });
  });
  const gridBottom = y0 + D.grid.length * (rowH + rowGap);
  legend(s, G.cellsX, gridBottom + 0.02, ["correct", "incorrect", "sql_invalid", "not_executed"]);

  // Five-model sheet
  const hdr = (t) => ({ text: t, options: { bold: true, color: C.text1, fill: { color: C.background2 } } });
  const rows = [[hdr("Model"), hdr("Access used in TD 1"), hdr("Public index (28/09)"),
    hdr("Paid route, same model"), hdr("In / out, USD per M"), hdr("Price date")]];
  D.sheet.forEach((m) => rows.push([{ text: m.model, options: { bold: true } }, m.access, m.index,
    m.paid_route, m.price, m.price_date]));
  s.addTable(rows, { x: 0.5, y: 5.0, w: 9.4, colW: [1.85, 1.5, 1.45, 2.2, 1.45, 0.95], rowH: 0.27,
    fontSize: 11, color: C.text1, margin: [0, 0.06, 0, 0.06], valign: "middle",
    border: { type: "solid", pt: 0.5, color: HEX.accent6 }, objectName: "five-model sheet" });

  // Right panel: the two key figures and the causes
  const px = 10.2, pw = 2.63;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: px, y: 1.6, w: pw, h: 5.17, rectRadius: 0.08,
    fill: { color: C.background2 }, line: { type: "none" }, objectName: "panel" });
  const ix = px + 0.2, iw = pw - 0.4;
  s.addText(D.period_product_correct, { x: ix, y: 1.72, w: iw, h: 0.55, fontSize: 32, bold: true, color: C.accent1, margin: 0, isTextBox: true });
  s.addText("period and product cells correct", { x: ix, y: 2.27, w: iw, h: 0.3, fontSize: 12, color: C.text1, margin: 0, isTextBox: true });
  s.addText(D.failed_on_age, { x: ix, y: 2.7, w: iw, h: 0.55, fontSize: 32, bold: true, color: C.accent2, margin: 0, isTextBox: true });
  s.addText("wrong or invalid answers involve a customer's age", { x: ix, y: 3.25, w: iw, h: 0.48, fontSize: 12, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  s.addText("Causes, read from the SQL", { x: ix, y: 3.88, w: iw, h: 0.3, fontSize: 13, bold: true, color: C.text1, margin: 0, isTextBox: true });
  D.causes.forEach((c, k) => {
    const y = 4.25 + k * 0.49;
    s.addText(String(c.count), { x: ix, y, w: 0.38, h: 0.45, fontSize: 18, bold: true, color: C.accent2, margin: 0, valign: "middle", isTextBox: true });
    s.addText(c.cause, { x: ix + 0.42, y, w: iw - 0.42, h: 0.45, fontSize: 11, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  });

  footer(s, "Sources: td1/results/model-question-comparison-en.csv (100 cells), td1/results/five-model-summary-en.csv (sheet), reports/td1.md (causes). Costs on slide 3 use the Groq Developer prices of 02/12/2026 (td3/day-prices.csv).");
  s.addNotes([
    "Where each figure comes from:",
    `- Grid and scores: td1/results/model-question-comparison-en.csv, column status, one row per cell (100 rows). Totals: ${D.totals.correct} correct, ${D.totals.incorrect} incorrect, ${D.totals.sql_invalid} invalid SQL, ${D.totals.not_executed} not executed. Same counts with: python skeleton-multi-llm-en.py --rates`,
    "- qwen C18: two HTTP 429 refusals (traces-td1.csv, 13:46:26 and 13:46:34 UTC). The model never received the question, so it is 'not executed', not an error.",
    `- ${D.period_product_correct} and ${D.failed_on_age}: every failed cell is in the age or combined families (C02, C08-C11, C15-C19).`,
    "- Causes: reports/td1.md, section 'Causes of failure, read from the traces'; cells per cause: " + D.causes.map((c) => `${c.cause}: ${c.cells}`).join(" | "),
    "- Sheet: td1/results/five-model-summary-en.csv. Index from the 28/09/2026 portfolio; prices of the paid OpenRouter route of the same model. Cohere and Dots: only a :free route, no paid route of the exact same model, so N/A.",
    "- Limit: one run per model and per question; a frequency over 20 questions is an observation of the exercise, not an error rate.",
    "Rebuild: python td3/slides/slides_data.py, then node td3/slides/build_slides_1_2.js",
  ].join("\n"));
}

// =================== Slide 2: the quorum and the wrong consensus ===================
{
  const s = pres.addSlide({ masterName: "TITLE_ONLY" });
  s.addText("Quorum and wrong consensus: agreement is not correctness", { placeholder: "title" });
  s.addText("TD 2 · vote_k_sur_n replayed on the TD 1 traces (real, no new call) · a member without a valid answer stays in n and does not vote",
    { x: 0.5, y: 1.05, w: 12.33, h: 0.35, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });

  const top = 1.6;
  familyHeader(s, top);
  const best = D.grid[0];
  const lines = [
    { label: "gpt-oss-120b alone", sub: "best single model", cells: best.cells.map((k) => (k === "correct" ? "correct" : "wrong")) },
    { label: "2-of-3 quorum", sub: "120b, cohere, qwen", cells: D.votes["2-of-3"] },
    { label: "3-of-5 quorum", sub: "all five models", cells: D.votes["3-of-5"] },
  ];
  const rowH = 0.46, rowGap = 0.08, y0 = top + 0.62;
  s.addText("right · wrong · none", { x: gridEnd + 0.12, y: top + 0.3, w: 1.6, h: 0.25, fontSize: 10, color: C.text2, margin: 0, isTextBox: true });
  lines.forEach((l, j) => {
    const y = y0 + j * (rowH + rowGap);
    s.addText([{ text: l.label, options: { bold: true, fontSize: 12, breakLine: true } },
      { text: l.sub, options: { fontSize: 10, color: C.text2 } }],
      { x: G.x0, y, w: G.labelW - 0.1, h: rowH, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
    l.cells.forEach((k, i) => cell(s, colX(i), y, rowH, k, `${l.label} ${D.order[i]} ${k}`));
    const n = (k) => l.cells.filter((x) => x === k).length;
    s.addText([{ text: String(n("correct")), options: { color: C.accent1 } }, { text: " · " },
      { text: String(n("wrong")), options: { color: C.accent2 } }, { text: " · " },
      { text: String(n("abstain")) }],
      { x: gridEnd + 0.12, y, w: 1.6, h: rowH, fontSize: 16, bold: true, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  });
  // markers under the columns where the decision changes between 2-of-3 and 3-of-5
  const yM = y0 + lines.length * (rowH + rowGap) - 0.02;
  D.changed.forEach((c) => {
    const i = D.order.indexOf(c);
    s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: colX(i) + 0.06, y: yM, w: 0.16, h: 0.13,
      fill: { color: C.text1 }, line: { type: "none" }, objectName: `changed ${c}` });
  });
  const yL = yM + 0.2;
  legend(s, G.cellsX, yL, ["correct", "wrong", "abstain"]);
  s.addShape(pres.shapes.ISOSCELES_TRIANGLE, { x: 8.55, y: yL + 0.08, w: 0.16, h: 0.13, fill: { color: C.text1 }, line: { type: "none" } });
  s.addText("decision changes from 2-of-3 to 3-of-5", { x: 8.78, y: yL, w: 3.2, h: 0.3, fontSize: 11, color: C.text1, margin: 0, valign: "middle", isTextBox: true });

  // Right: the reading of the vote
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 10.55, y: 1.6, w: 2.28, h: 2.3, rectRadius: 0.08,
    fill: { color: C.background2 }, line: { type: "none" }, objectName: "reading" });
  s.addText("No vote beats 120b alone. The vote turns disagreements into abstentions; it does not create accuracy.",
    { x: 10.7, y: 1.7, w: 1.98, h: 2.1, fontSize: 13, italic: true, color: C.text1, margin: 0, valign: "middle", isTextBox: true });

  // Bottom left: C10 card
  const cy = 4.45, ch = 2.35;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: cy, w: 7.55, h: ch, rectRadius: 0.08,
    fill: { color: C.background1 }, line: { color: C.accent6, width: 1 }, shadow: { type: "outer", color: "1F2933", opacity: 0.12, blur: 6, offset: 2, angle: 90 }, objectName: "C10 card" });
  s.addText([{ text: "C10, a real wrong consensus", options: { bold: true, fontSize: 16, color: C.accent2 } },
    { text: "   revenue of orders placed at age exactly 25, in cents", options: { fontSize: 12, color: C.text2 } }],
    { x: 0.7, y: cy + 0.12, w: 7.2, h: 0.4, margin: 0, valign: "middle", isTextBox: true });
  const ref = D.c10.reference;
  const names = { "120b": "gpt-oss-120b", "20b": "gpt-oss-20b", cohere: "north-mini-code", qwen: "qwen3.8-27b", dots: "dots-3-note" };
  ["120b", "20b", "cohere", "qwen", "dots"].forEach((m, k) => {
    const ok = D.c10.ballots[m] === ref;
    const x = 0.7 + k * 1.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: cy + 0.62, w: 1.35, h: 0.72, rectRadius: 0.06,
      fill: { color: ok ? C.accent1 : C.accent2 }, line: { type: "none" }, objectName: `C10 ballot ${m}` });
    s.addText([{ text: names[m], options: { fontSize: 10, breakLine: true } },
      { text: D.c10.ballots[m], options: { fontSize: 16, bold: true } }],
      { x, y: cy + 0.62, w: 1.35, h: 0.72, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true });
  });
  s.addText([
    { text: `2-of-3 keeps ${D.c10.ballots.cohere} (cohere + qwen); 3-of-5 keeps it too (3 votes against 2). Reference: ${ref}.`, options: { breakLine: true } },
    { text: "Three families make the same mistake: 'year difference = 25, birthday passed' misses customers C004, C005, C007 and C022, i.e. 439570 cents." },
  ], { x: 0.7, y: cy + 1.45, w: 7.2, h: 0.82, fontSize: 12, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true });

  // Bottom right: what would have detected it
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 8.35, y: cy, w: 4.48, h: ch, rectRadius: 0.08,
    fill: { color: C.background2 }, line: { type: "none" }, objectName: "detection" });
  s.addText("What would have detected it", { x: 8.55, y: cy + 0.12, w: 4.1, h: 0.4, fontSize: 16, bold: true, color: C.text1, margin: 0, valign: "middle", isTextBox: true });
  s.addText([
    { text: "A deterministic check against the reference query (order between birth + 25 y and birth + 26 y) gives " + ref + ".", options: { bullet: { indent: 14 }, breakLine: true } },
    { text: `Not a bigger quorum: 3-of-5 keeps C10 wrong. It only turns C19 (${D.c19.ballots.cohere} vs ${D.c19.reference}) into an abstention.`, options: { bullet: { indent: 14 }, breakLine: true } },
    { text: "Hence our rule: on age families, no quorum but a deterministic check.", options: { bullet: { indent: 14 }, bold: true } },
  ], { x: 8.55, y: cy + 0.58, w: 4.1, h: 1.7, fontSize: 12, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true });

  footer(s, "Sources: vote-td2-2of3-vs-3of5.csv (20 decisions), reports/td2.md (reading), reports/td2/step2-wrong-consensus-pair-B.md (C10, independent SQLite check). C10 and C19 are real cases from traces-td1.csv, not synthetic.");
  s.addNotes([
    "Where each figure comes from:",
    "- The 20 decisions: vote-td2-2of3-vs-3of5.csv, made by td2_vote_table.py with Orchestrateur.vote_k_sur_n of skeleton-multi-llm-en.py (TD 2, pair A).",
    `- 2-of-3: ${JSON.stringify(D.vote_summary["2-of-3"])}; wrong ${D.wrong["2-of-3"].join(", ")}; abstentions ${D.abstain["2-of-3"].join(", ")}.`,
    `- 3-of-5: ${JSON.stringify(D.vote_summary["3-of-5"])}; wrong ${D.wrong["3-of-5"].join(", ")}; abstentions ${D.abstain["3-of-5"].join(", ")}.`,
    `- Decisions that change between the two quorums: ${D.changed.join(", ")} (reports/td2.md, 'The four questions where the decision changes').`,
    "- gpt-oss-120b alone: 20/20 in td1/results/model-question-comparison-en.csv.",
    "- C10 ballots: column ballots_5 of vote-td2-2of3-vs-3of5.csv; SQL of qwen and dots and the per-customer check (C004, C005, C007, C022, 439570 missing cents) in reports/td2/step2-wrong-consensus-pair-B.md.",
    "- Reference check: date(o.date) >= date(c.birth_date,'+25 years') AND date(o.date) < date(c.birth_date,'+26 years') on data/boutique.sqlite gives 558980.",
    "- Limits: one run per model; C02, C15, C16 and C19 hang on one vote. 120b and 20b are the same family (OpenAI gpt-oss), so 3-of-5 has four distinct families.",
  ].join("\n"));
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  const skill = process.env.PPTX_SKILL_DIR;
  if (skill) {
    const { applyTheme } = require(path.join(skill, "scripts", "apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log("written " + OUT);
})();
