const deck = require("./deck.json");

const C = {
  paper: "FAFBFC", white: "FFFFFF", ink: "14283E", body: "253C55", blue: "144D99",
  pale: "E9F0F9", rule: "C6D3E2", muted: "465D75", river: "0755B4",
  amber: "914D20", green: "30714D", greenPale: "E5F1E8", amberPale: "F3E8D9"
};

const tabs = ["Район", "Диагностика", "Концепция", "Мероприятия", "Реализация"];
const anchors = tabs.map((_, section) => deck.findIndex((p) => p.section === section && p.kind !== "cover" && p.kind !== "team"));
const shortWords = /(?<![\p{L}\p{N}])(?:в|во|к|ко|с|со|о|об|от|из|до|на|по|за|у|и|а|но|не|ни|для|при|под|над|без|или) +(?=[\p{L}\p{N}«])/giu;

module.exports = deck.map((page, index) => {
  const art = [];
  const t = (value, x, y, w, h, size, weight = "Regular", color = C.ink, link) =>
    art.push({ type: "text", value: value.replace(shortWords, (word) => word.trimEnd() + "\u00a0"),
      x, y, w, h, size, weight, color, link });
  const box = (x, y, w, h, color) => art.push({ type: "box", x, y, w, h, color });
  const line = (x, y, x2, y2, color = C.rule, width = 2) =>
    art.push({ type: "line", x, y, x2, y2, color, width });
  const image = (asset, x, y, w, h, mode = "FIT") =>
    art.push({ type: "image", asset, x, y, w, h, mode });
  const icon = (name, x, y, size, color = C.blue) =>
    art.push({ type: "icon", name, x, y, size, color });
  const dot = (x, y, size, color) => art.push({ type: "dot", x, y, size, color });
  const paragraph = (value, x, y, w, h, size = 42) => t(value, x, y, w, h, size, "Regular", C.body);

  if (page.kind === "cover") {
    box(0, 0, 1920, 1080, C.ink);
    t(page.title, 84, 55, 1760, 121, 102, "Bold", C.white);
    t(page.lead, 89, 189, 1730, 86, 60, "Bold", C.white);
    image(page.asset, 84, 306, 1752, 635, "FILL");
    t(page.body, 86, 982, 833, 64, 37, "Regular", "D7E5F4");
    t(page.source, 955, 997, 881, 45, 22, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  if (page.kind === "closing") {
    box(0, 0, 1920, 1080, C.ink);
    image(page.asset, 960, 0, 960, 1080, "FILL");
    t(page.title, 84, 76, 840, 290, 116, "Bold", C.white);
    t(page.lead, 84, 391, 805, 70, 42, "Bold", "B8D8FC");
    page.items.forEach(([glyph, title], i) => {
      const y = 519 + 113 * i;
      icon(glyph, 86, y + 3, 46, "A7D2FC");
      t(title, 157, y, 715, 74, 39, "Regular", C.white);
      line(84, y + 77, 875, y + 77, "526E8A");
    });
    t(page.source, 84, 983, 836, 72, 23, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  box(0, 0, 1920, 1080, C.paper);
  tabs.forEach((section, i) => {
    const x = 84 + i * 254;
    const active = i === page.section;
    t(section, x, 26, 243, 35, 27, active ? "Bold" : "Regular", active ? C.blue : C.muted, anchors[i] + 1);
    line(x, 66, x + 237, 66, active ? C.blue : C.rule, active ? 4 : 2);
  });
  t(page.title, 84, 94, 1750, 111, page.title.length > 41 ? 62 : 70, "Bold");
  image("itmo.png", 1694, 28, 142, 57);
  line(84, 1013, 1836, 1013);
  t(page.source, 84, 1030, 1705, 35, 23, "Regular", C.muted, page.url);
  t(String(index + 1).padStart(2, "0"), 1790, 1028, 46, 37, 25, "Bold", C.blue);

  function mapFrame() {
    image(page.asset, 84, 211, 1120, 784);
    line(1238, 212, 1238, 991);
  }

  if (page.kind === "locator") {
    mapFrame();
    t(page.lead, 1281, 231, 554, 73, 47, "Bold", C.blue);
    paragraph(page.body, 1281, 320, 550, 292, 38);
    page.items.forEach(([glyph, head, body], i) => {
      const y = 636 + i * 170;
      line(1281, y - 18, 1835, y - 18);
      icon(glyph, 1281, y, 40);
      t(head, 1337, y - 4, 493, 63, 33, "Bold");
      paragraph(body, 1337, y + 50, 495, 124, 31);
    });
  }

  if (page.kind === "photos") {
    paragraph(page.lead, 84, 218, 1630, 110, 39);
    page.items.forEach(([asset, head, body, url], i) => {
      const x = 84 + i * 596;
      image(asset, x, 354, 560, 420, "FILL");
      t(head, x, 800, 550, 105, 35, "Bold");
      t(body, x, 922, 540, 53, 30, "Regular", C.blue, url);
    });
  }

  if (page.kind === "bars") {
    mapFrame();
    t(page.lead, 1280, 227, 552, 86, 64, "Bold", C.blue);
    paragraph(page.body, 1280, 328, 552, 232, 37);
    const fills = ["96446C", "1D64A8", "348367", "B9712F"];
    page.items.forEach(([label, value], i) => {
      const y = 583 + i * 97;
      const width = 340 * Number(value) / page.scale;
      t(label, 1280, y, 449, 43, 33, "Bold");
      box(1280, y + 53, width, 19, fills[i]);
      t(value, 1296 + width, y + 39, 102, 42, 35, "Bold");
    });
  }

  if (["focus", "quarter", "water-map"].includes(page.kind)) {
    mapFrame();
    t(page.lead, 1280, 224, 552, 105, 43, "Bold", C.blue);
    paragraph(page.body, 1280, 341, 550, 269, 37);
    page.items.forEach(([glyph, head, body], i) => {
      const y = 635 + i * 170;
      line(1280, y - 13, 1834, y - 13);
      icon(glyph, 1280, y, 39);
      t(head, 1334, y, 483, 57, 34, "Bold");
      paragraph(body, 1334, y + 55, 487, 112, 31);
    });
  }

  if (page.kind === "team") {
    t(page.lead, 84, 230, 1650, 74, 49, "Bold", C.blue);
    paragraph(page.body, 84, 331, 1570, 71, 42);
    page.items.forEach(([name], i) => {
      const x = i < 3 ? 84 : 946;
      const y = 496 + i % 3 * 147;
      line(x, y, x + 763, y, C.rule);
      t(name, x, y + 25, 755, 86, 55, "Bold");
    });
  }

  if (page.kind === "sources") {
    page.items.forEach(([name, url], i) => {
      const x = i < 5 ? 84 : 966;
      const y = 242 + i % 5 * 137;
      line(x, y, x + 833, y);
      t(name, x, y + 23, 830, 86, 39, "Bold", C.blue, url);
    });
  }

  if (page.kind === "population-fact") {
    t(page.lead, 90, 270, 1000, 248, 201, "Bold", C.blue);
    paragraph(page.body, 100, 539, 956, 160, 52);
    line(1080, 276, 1080, 884);
    page.items.forEach(([head, body], i) => {
      const y = 320 + i * 294;
      t(head, 1140, y, 675, 68, 46, "Bold");
      paragraph(body, 1142, y + 91, 660, 177, 42);
    });
  }

  if (page.kind === "concept") {
    paragraph(page.lead, 84, 220, 1675, 130, 43);
    line(220, 479, 1440, 479, C.blue, 5);
    page.items.forEach(([glyph, head, body], i) => {
      const x = 84 + i * 596;
      dot(x + 58, 425, 108, i === 2 ? C.green : C.blue);
      icon(glyph, x + 84, 451, 56, C.white);
      t(head, x, 607, 550, 72, 49, "Bold");
      paragraph(body, x, 709, 528, 221, 40);
    });
  }

  if (page.kind === "demography") {
    t(page.lead, 84, 237, 1060, 70, 44, "Bold");
    const colors = [C.blue, "CDD9E8", C.green];
    let x = 84;
    page.items.forEach(([, value], i) => {
      const w = 1752 * parseFloat(value.replace(",", ".")) / 100;
      box(x, 377, w, 128, colors[i]);
      t(value, x + 22, 411, w - 35, 66, 52, "Bold", i === 1 ? C.ink : C.white);
      x += w;
    });
    page.items.forEach(([head], i) => {
      const labelX = 84 + 596 * i;
      dot(labelX, 551, 24, colors[i]);
      t(head, labelX + 43, 539, 490, 102, 37, "Bold");
    });
    box(84, 731, 1752, 186, C.pale);
    paragraph(page.body, 119, 770, 1665, 130, 43);
  }

  if (page.kind === "program") {
    paragraph(page.lead, 84, 220, 1630, 109, 40);
    page.items.forEach(([glyph, head, body], i) => {
      const x = 84 + 596 * i;
      const color = i === 2 ? C.green : C.blue;
      box(x, 417, 560, 418, i === 2 ? C.greenPale : C.pale);
      dot(x + 22, 447, 114, color);
      icon(glyph, x + 48, 473, 62, C.white);
      t(head, x + 24, 600, 510, 59, 48, "Bold");
      paragraph(body, x + 24, 674, 510, 150, 35);
    });
    line(84, 858, 1836, 858);
    paragraph(page.body, 84, 887, 1705, 88, 37);
  }

  if (page.kind === "modules") {
    mapFrame();
    page.items.forEach(([glyph, head, body], i) => {
      const y = 235 + i * 185;
      if (i) line(1281, y - 18, 1834, y - 18);
      icon(glyph, 1280, y + 1, 43);
      t(head, 1336, y, 495, 61, 36, "Bold");
      paragraph(body, 1336, y + 66, 495, 102, 35);
    });
  }

  if (page.kind === "water") {
    paragraph(page.lead, 84, 220, 1590, 112, 43);
    box(150, 408, 1580, 6, C.blue);
    page.items.forEach(([glyph, head, body], i) => {
      const x = 84 + i * 596;
      dot(x + 42, 357, 108, C.blue);
      icon(glyph, x + 66, 381, 60, C.white);
      t(head, x, 510, 540, 77, 49, "Bold");
      paragraph(body, x, 613, 508, 196, 39);
    });
    box(84, 838, 1752, 116, C.pale);
    t(page.body, 116, 863, 1684, 79, 35, "Regular", C.body);
  }

  if (page.kind === "yard") {
    const sx = 84, sy = 217, w = 1120;
    box(sx, sy, w, 765, C.pale);
    box(sx + 88, sy + 68, w - 174, 117, "CDD9E8");
    box(sx + 88, sy + 184, 122, 352, "CDD9E8");
    box(sx + 88, sy + 533, 531, 118, "CDD9E8");
    t("Жилые дома", sx + 119, sy + 102, 650, 58, 41, "Bold");
    box(sx + 255, sy + 221, 552, 76, C.greenPale);
    icon("armchair", sx + 274, sy + 237, 47, C.green);
    t("Отдых у входов", sx + 340, sy + 239, 443, 52, 37, "Bold", C.green);
    box(sx + 211, sy + 337, 762, 79, C.blue);
    icon("footprints", sx + 232, sy + 355, 45, C.white);
    t("Непрерывный проход", sx + 298, sy + 359, 620, 53, 37, "Bold", C.white);
    box(sx + 272, sy + 458, 537, 73, C.greenPale);
    icon("baby", sx + 280, sy + 474, 42, C.green);
    t("Игры и встречи", sx + 339, sy + 473, 445, 50, 35, "Bold", C.green);
    box(sx + 845, sy + 451, 190, 180, C.amberPale);
    icon("car-front", sx + 910, sy + 469, 55, C.amber);
    t("Парковка\nпо краю", sx + 865, sy + 536, 158, 82, 30, "Bold", C.amber);
    line(sx + 42, sy + 678, sx + w - 42, sy + 678, "7A8FA7", 4);
    t("Проезд для служб", sx + 61, sy + 694, 700, 52, 34, "Bold", C.body);
    paragraph(page.lead, 1270, 238, 565, 153, 38);
    page.items.forEach(([glyph, head, body], i) => {
      const y = 411 + i * 192;
      line(1270, y - 14, 1837, y - 14);
      icon(glyph, 1270, y, 40);
      t(head, 1323, y, 510, 53, 34, "Bold");
      paragraph(body, 1323, y + 56, 510, 126, 33);
    });
  }

  if (page.kind === "library") {
    mapFrame();
    icon("map-pin", 1280, 243, 49);
    t(page.lead, 1345, 246, 480, 120, 42, "Bold", C.blue);
    paragraph(page.body, 1280, 391, 552, 256, 37);
    page.items.forEach(([glyph, head], i) => {
      const y = 684 + i * 128;
      line(1280, y - 14, 1835, y - 14);
      icon(glyph, 1280, y + 13, 43);
      t(head, 1340, y + 14, 485, 107, 34, "Bold");
    });
  }

  if (page.kind === "matrix") {
    const xs = [102, 364, 1020];
    box(84, 214, 1752, 75, C.ink);
    ["Где", "Что проверить", "Что сделать"].forEach((meta, i) =>
      t(meta, xs[i], 229, [250, 602, 775][i], 53, 36, "Bold", C.white));
    page.items.forEach(([glyph, place, owner, action], i) => {
      const y = 289 + i * 217;
      box(84, y, 1752, 217, i % 2 === 0 ? C.pale : C.paper);
      icon(glyph, xs[0], y + 35, 50);
      t(place, xs[0], y + 102, 250, 72, 36, "Bold", C.blue);
      t(owner, xs[1], y + 54, 602, 150, 43, "Bold");
      paragraph(action, xs[2], y + 49, 774, 157, 39);
    });
  }

  if (page.kind === "timeline") {
    line(149, 386, 1734, 386, C.blue, 5);
    page.items.forEach(([date, head, body], i) => {
      const x = 84 + i * 596;
      t(date, x, 252, 540, 89, 59, "Bold", C.blue);
      dot(x + 48, 369, 38, C.blue);
      t(head, x, 441, 540, 130, 54, "Bold");
      paragraph(body, x, 586, 512, 206, 40);
    });
    box(84, 828, 1752, 128, C.pale);
    icon("circle-check", 111, 863, 49);
    t(page.body, 179, 857, 1610, 92, 38, "Regular", C.body);
  }

  return { title: page.title, art };
});
