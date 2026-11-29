const fs = require("fs");
const path = require("path");
const PptxGenJS = require("pptxgenjs");
const pages = require("./deck.json");
const scenes = require("./layout");
const { icons } = require("./assets/lucide.json");
icons["project-mark"] = fs.readFileSync(path.join(__dirname, "assets", "okhta-mark.svg"), "utf8");

const assets = (asset) => path.join(__dirname, "assets", asset);
const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";
pptx.title = "Малая Охта 2027–2035";
pptx.lang = "ru-RU";
const inches = (x) => x / 144;

function geometry(x, y, w, h) {
  return { x: inches(x), y: inches(y), w: inches(w), h: inches(h) };
}

function imageGeometry({ asset, mode, x, y, w, h }) {
  const ratios = { "itmo.png": 180 / 69 };
  const ratio = ratios[asset] || 2000 / 1400;
  if (mode === "FILL") return geometry(x, y, w, h);
  const width = Math.min(w, h * ratio);
  const height = width / ratio;
  return geometry(x + (w - width) / 2, y + (h - height) / 2, width, height);
}

for (const [index, scene] of scenes.entries()) {
  const slide = pptx.addSlide();
  if (pages[index].notes) slide.addNotes(pages[index].notes);
  for (const node of scene.art) {
    const { x, y, w, h, color, size } = node;
    if (node.type === "text") {
      slide.addText(node.value, {
        ...geometry(x, y, w, h), fontFace: "Golos Text", fontSize: size / 2,
        color, bold: node.weight === "Bold", margin: 0, valign: "top", breakLine: false,
        hyperlink: typeof node.link === "string" ? { url: node.link, color, underline: false }
          : node.link ? { slide: node.link, color, underline: false } : undefined
      });
    } else if (node.type === "image") {
      slide.addImage({ path: assets(node.asset), ...imageGeometry(node) });
    } else if (node.type === "line") {
      slide.addShape(pptx.ShapeType.line, {
        ...geometry(x, y, node.x2 - x, node.y2 - y), line: { color, width: node.width / 2 }
      });
    } else if (node.type === "icon") {
      const svg = icons[node.name].replaceAll("currentColor", "#" + color);
      slide.addImage({ data: "image/svg+xml;base64," + Buffer.from(svg).toString("base64"),
        ...geometry(x, y, size, size) });
    } else {
      const shape = node.type === "dot" ? pptx.ShapeType.ellipse :
        node.radius ? pptx.ShapeType.roundRect : pptx.ShapeType.rect;
      slide.addShape(shape, { ...geometry(x, y, size || w, size || h),
        line: { transparency: 100 }, fill: { color }, radius: inches(node.radius || 0) });
    }
  }
}

const manuscript = pages.map((page, index) => [
  `## ${String(index + 1).padStart(2, "0")}. ${page.title.replaceAll("\n", " ")}`,
  page.lead, page.body,
  ...(page.items || []).map((item) => {
    if (page.kind === "library-photos") return `![${item[1]}](assets/${item[0]})`;
    if (page.kind === "photos") return `- **${item[1]}** [${item[2]}](${item[3]})`;
    const values = icons[item[0]] ? item.slice(1) : item;
    return `- **${values[0]}** ${values.slice(1).join(". ").replaceAll("..", ".")}`.trim();
  }),
  ...(page.comparison || []).map(([place, value, count]) => `- **${place}** ${value} (${count})`),
  ...(page.city || []).map(([group, value]) => `- Санкт-Петербург · ${group.toLowerCase()} · ${value}`),
  page.asset && `![Иллюстрация](assets/${page.asset})`,
  page.proposal && `![Проект на исходном снимке](assets/${page.proposal})`,
  page.photo && `![${page.photoCredit}](assets/${page.photo})

[${page.photoCredit}](${page.photoUrl})`,
  ...(page.kind === "photos" ? page.items.map(([asset, title]) => `![${title}](assets/${asset})`) : []),
  page.notes && `**Для выступления.** ${page.notes}`,
  page.url ? `[${page.source}](${page.url})` : `_${page.source}_`
].filter(Boolean).join("\n\n"));

fs.writeFileSync(path.join(__dirname, "slides.md"),
  "# Малая Охта. Сценарий защиты\n\n" + manuscript.join("\n\n") + "\n");
pptx.writeFile({ fileName: path.join(__dirname, "malaya_okhta_strategy_draft.pptx") }).catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
