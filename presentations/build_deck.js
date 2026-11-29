const fs = require("fs");
const path = require("path");
const PptxGenJS = require("pptxgenjs");
const slides = require("./deck.json");

const assets = (asset) => path.join(__dirname, "assets", asset);
const deck = new PptxGenJS();
deck.layout = "LAYOUT_WIDE";
deck.title = "Малая Охта 2027–2035";
deck.lang = "ru-RU";
const palette = { paper: "F7F1E7", ink: "252B27", teal: "146A61", clay: "9C4C36", muted: "625950", rule: "D9CABC" };
const scale = 144;
const px = (x) => x / scale;

function text(slide, value, x, y, w, h, size, options = {}) {
  slide.addText(value, { x: px(x), y: px(y), w: px(w), h: px(h), margin: 0,
    fontFace: options.display ? "Dela Gothic One" : "Inter", fontSize: size / 2,
    color: options.color || palette.ink, bold: options.bold || false, valign: "top",
    breakLine: false, fit: "shrink" });
}

function image(slide, asset, x, y, w, h, cover = false) {
  const file = assets(asset);
  const aspect = asset === "workshop.jpg" ? 608 / 909 :
    asset === "itmo.png" ? 180 / 69 : 2000 / 1400;
  if (!cover) {
    const width = Math.min(w, h * aspect);
    const height = width / aspect;
    x += (w - width) / 2;
    y += (h - height) / 2;
    w = width;
    h = height;
  }
  slide.addImage({ path: file, x: px(x), y: px(y), w: px(w), h: px(h) });
}

function rule(slide, x, y, w, color = palette.rule) {
  slide.addShape(deck.ShapeType.line, { x: px(x), y: px(y), w: px(w), h: 0,
    line: { color, width: 1.25 } });
}

for (const [index, page] of slides.entries()) {
  const slide = deck.addSlide();
  const cover = ["cover", "end"].includes(page.kind);
  slide.background = { color: palette.paper };
  if (cover) {
    image(slide, page.asset, 980, 0, 940, 1080, true);
    text(slide, page.section, 96, 145, 800, 60, 27, { color: palette.teal, bold: true });
    text(slide, page.title, 96, 300, 825, 245, 78, { display: true });
    text(slide, page.lead, 96, 605, 810, 110, 43, { display: true, color: palette.teal });
    text(slide, page.body, 96, 770, 820, 100, 33);
    text(slide, page.source, 96, 996, 815, 44, 21, { color: palette.muted });
    continue;
  }
  text(slide, page.section, 96, 62, 1300, 45, 24, { color: palette.teal, bold: true });
  text(slide, page.title, 96, 125, 1480, 160, 51, { display: true });
  image(slide, "itmo.png", 1670, 52, 155, 65);
  rule(slide, 96, 944, 1728);
  text(slide, page.source, 96, 975, 1615, 50, 22, { color: palette.muted });
  text(slide, String(index + 1).padStart(2, "0"), 1765, 975, 65, 45, 23, { color: palette.teal, bold: true });
  if (page.kind === "image") {
    image(slide, page.asset, 1040, 280, 750, 635);
    text(slide, page.lead, 96, 360, 825, 188, 55, { display: true, color: palette.teal });
    text(slide, page.body, 96, 590, 825, 250, 38);
  } else if (page.kind === "map") {
    image(slide, page.asset, 96, 275, 930, 650);
    const h = page.items.length === 4 ? 152 : 198;
    page.items.forEach(([head, body], i) => {
      const y = 295 + i * h;
      rule(slide, 1095, y, 725);
      text(slide, head, 1095, y + 20, 730, 52, 31, { color: palette.teal, bold: true });
      text(slide, body, 1095, y + 77, 730, h - 84, 28);
    });
  } else if (page.kind === "courtyard") {
    page.items.forEach(([head, body], i) => {
      const x = 96 + i * 580;
      slide.addShape(deck.ShapeType.rect, { x: px(x), y: px(306), w: px(500), h: px(365),
        fill: { color: ["E6D9C4", "DCE6D7", "E8D7CC"][i] }, line: { transparency: 100 } });
      text(slide, head, x + 34, 367, 427, 74, 43, { display: true });
      text(slide, body, x + 34, 467, 423, 180, 31);
      slide.addShape(deck.ShapeType.line, { x: px(x + 245), y: px(671), w: 0, h: px(83),
        line: { color: palette.teal, width: 2 } });
    });
    slide.addShape(deck.ShapeType.rect, { x: px(96), y: px(752), w: px(1660), h: px(80),
      fill: { color: palette.teal }, line: { transparency: 100 } });
    text(slide, "Непрерывный пешеходный проход", 130, 774, 1500, 45, 32,
      { bold: true, color: "FFFFFF" });
  } else {
    if (page.kind === "timeline") rule(slide, 96, 372, 1660, palette.teal);
    page.items.forEach(([head, body], i) => {
      const x = 96 + i * 580;
      if (page.kind !== "timeline") rule(slide, x, 372, 500, [palette.teal, palette.clay, palette.teal][i]);
      text(slide, head, x, 427, 500, 135, 47, { display: true });
      text(slide, body, x, 590, 490, 270, 34);
    });
  }
}

const manuscript = slides.map((slide, index) =>
  [`## ${String(index + 1).padStart(2, "0")}. ${slide.title}`, slide.lead, slide.body,
    ...(slide.items || []).map(([head, body]) => `- **${head}.** ${body}`),
    slide.asset && `![Иллюстрация](assets/${slide.asset})`,
    `_Источник — ${slide.source}._`].filter(Boolean).join("\n\n"));
fs.writeFileSync(path.join(__dirname, "slides.md"), "# Малая Охта. Сценарий защиты\n\n" +
  manuscript.join("\n\n") + "\n");
deck.writeFile({ fileName: path.join(__dirname, "malaya_okhta_strategy_draft.pptx") }).catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
