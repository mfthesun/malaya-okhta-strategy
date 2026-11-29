const deck = require("./deck.json");

const C = {
  paper: "F4F8FD", white: "FFFFFF", ink: "14283E", body: "253C55", blue: "144D99",
  pale: "E9F0F9", rule: "C6D3E2", muted: "465D75", river: "0755B4",
  amber: "914D20", green: "30714D", greenPale: "E5F1E8", amberPale: "F3E8D9"
};

const tabs = ["Район", "Диагностика", "Концепция", "Мероприятия", "Реализация"];
const tabIcons = ["map-pin", "building-2", "route", "signpost", "circle-check"];
const shortWords = /(?<![\p{L}\p{N}])(?:в|во|к|ко|с|со|о|об|от|из|до|на|по|за|у|и|а|но|не|ни|для|при|под|над|без|или) +(?=[\p{L}\p{N}«])/giu;

module.exports = deck.map((page, index) => {
  const art = [];
  const t = (value, x, y, w, h, size, weight = "Regular", color = C.ink, link) =>
    art.push({ type: "text", value: value.replace(shortWords, (word) => word.trimEnd() + "\u00a0"),
      x, y, w, h, size, weight, color, link });
  const box = (x, y, w, h, color, radius = 0) => art.push({ type: "box", x, y, w, h, color, radius });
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
    t(page.title, 84, 72, 1610, 152, 118, "Bold", C.white);
    icon("project-mark", 1690, 92, 116, "D7E5F4");
    image(page.asset, 84, 249, 1752, 692, "FILL");
    t(page.body, 86, 982, 833, 64, 37, "Regular", "D7E5F4");
    t(page.source, 955, 997, 881, 45, 22, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  if (page.kind === "closing") {
    box(0, 0, 1920, 1080, C.ink);
    image(page.asset, 1010, 0, 910, 1080, "FILL");
    t(page.title, 84, 76, 840, 290, 116, "Bold", C.white);
    t(page.lead, 84, 391, 805, 70, 42, "Bold", "B8D8FC");
    page.items.forEach(([glyph, title], i) => {
      const y = 519 + 113 * i;
      icon(glyph, 86, y + 3, 46, "A7D2FC");
      t(title, 157, y, 784, 79, 37, "Regular", C.white);
      line(84, y + 88, 943, y + 88, "526E8A");
    });
    icon("project-mark", 876, 942, 58, "D7E5F4");
    t(page.source, 84, 983, 770, 72, 23, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  box(0, 0, 1920, 1080, C.paper);
  tabs.forEach((section, i) => {
    const x = 84 + i * 286;
    const active = i === page.section;
    if (active) box(x, 20, 267, 61, "DFEBF9", 20);
    const color = active ? C.blue : C.muted;
    icon(tabIcons[i], x + 13, 35, 31, color);
    t(section, x + 57, 33, 208, 39, 28, active ? "Bold" : "Regular", color);
  });
  t(page.title, 84, 103, 1750, 103, page.title.length > 41 ? 60 : 66, "Bold");
  icon("project-mark", 1582, 30, 48, C.blue);
  image("itmo.png", 1694, 28, 142, 57);
  line(84, 1013, 1836, 1013);
  t(page.source, 84, 1030, 1705, 35, 23, "Regular", C.muted, page.url);
  t(String(index + 1).padStart(2, "0"), 1790, 1028, 46, 37, 25, "Bold", C.blue);

  function mapFrame() {
    image(page.asset, 66, 204, 1165, 816);
    line(1242, 211, 1242, 995);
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
    t(page.lead, 1280, 225, 552, 72, 40, "Bold", C.ink);
    page.comparison.forEach(([place, value, count], i) => {
      const y = 330 + i * 202;
      t(place, 1280, y, 510, 47, 34, "Bold");
      t(value, 1280, y + 54, 224, 69, 57, "Bold", C.blue);
      t(count, 1531, y + 74, 287, 43, 30, "Regular", C.muted);
      box(1280, y + 134, 528, 18, C.rule, 5);
      box(1280, y + 134, 528 * parseFloat(value.replace(",", ".")) / 100, 18, C.blue, 5);
    });
    paragraph(page.body, 1280, 765, 541, 198, 34);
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

  if (page.kind === "yard-render") {
    [["Снимок двора", page.asset], ["Предлагаемое благоустройство", page.proposal]].forEach(([head, photo], i) => {
      const x = 84 + i * 893;
      t(head, x, 216, 848, 65, 42, "Bold", i ? C.blue : C.ink);
      image(photo, x, 287, 846, 597, "FILL");
    });
    t(page.lead, 84, 913, 1730, 80, 37, "Bold");
  }

  if (page.kind === "shore") {
    mapFrame();
    t(page.lead, 1280, 223, 550, 104, 40, "Bold", C.blue);
    paragraph(page.body, 1280, 333, 550, 156, 33);
    page.items.forEach(([head, body], i) => {
      const y = 525 + 145 * i;
      line(1280, y - 11, 1832, y - 11);
      t(head, 1280, y, 552, 46, 34, "Bold");
      paragraph(body, 1280, y + 52, 550, 88, 28);
    });
  }

  if (page.kind === "population-fact") {
    t(page.lead, 87, 241, 840, 183, 145, "Bold", C.blue);
    paragraph(page.body, 94, 439, 805, 164, 50);
    line(956, 241, 956, 921);
    const values = [["Малая Охта", page.lead], ...page.items];
    values.forEach(([head, value], i) => {
      const y = 275 + i * 206;
      t(head, 1010, y, 748, 49, 37, "Bold");
      const width = 600 * Number(value.replaceAll(" ", "")) / 60000;
      box(1010, y + 70, width, 68, i === 0 ? C.blue : "54799B", 10);
      t(value, 1026, y + 82, 260, 54, 42, "Bold", C.white);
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
    t(page.lead, 84, 228, 1200, 62, 39, "Bold");
    const colors = [C.blue, "CBD9E8", C.green];
    [["Красногвардейский район", page.items], ["Санкт-Петербург", page.city]].forEach(([region, data], row) => {
      const y = 322 + row * 198;
      t(region, 84, y, 1000, 52, 35, "Bold");
      let x = 84;
      data.forEach(([, value], i) => {
        const w = 1752 * parseFloat(value.replace(",", ".")) / 100;
        box(x, y + 63, w, 87, colors[i]);
        t(value, x + 19, y + 79, w - 34, 56, 43, "Bold", i === 1 ? C.ink : C.white);
        x += w;
      });
    });
    page.items.forEach(([head], i) => {
      const x = 84 + 596 * i;
      dot(x, 720, 25, colors[i]);
      t(head, x + 42, 707, 491, 84, 33, "Bold");
    });
    box(84, 842, 1752, 124, C.pale, 22);
    paragraph(page.body, 118, 865, 1669, 92, 37);
  }

  if (page.kind === "program") {
    paragraph(page.lead, 84, 224, 1640, 100, 43);
    page.items.forEach(([glyph, head, body], i) => {
      const x = 84 + 900 * i;
      box(x, 397, 852, 379, i === 0 ? C.pale : C.greenPale, 25);
      const color = i === 0 ? C.blue : C.green;
      icon(glyph, x + 35, 428, 56, color);
      t(head, x + 35, 511, 775, 70, 49, "Bold", color);
      paragraph(body, x + 35, 607, 749, 146, 39);
    });
    paragraph(page.body, 84, 852, 1690, 112, 40);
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
    mapFrame();
    t(page.lead, 1281, 223, 548, 106, 43, "Bold", C.blue);
    paragraph(page.body, 1281, 346, 550, 234, 38);
    page.items.forEach(([glyph, head, body], i) => {
      const y = 610 + i * 167;
      line(1281, y - 13, 1836, y - 13);
      icon(glyph, 1281, y + 5, 39);
      t(head, 1335, y, 494, 50, 34, "Bold");
      paragraph(body, 1335, y + 55, 487, 102, 32);
    });
  }

  if (page.kind === "library") {
    mapFrame();
    icon("map-pin", 1280, 239, 44);
    t(page.lead, 1339, 239, 491, 82, 39, "Bold", C.blue);
    paragraph(page.body, 1280, 330, 550, 154, 36);
    image(page.photo, 1280, 500, 549, 343, "FILL");
    t(page.photoCredit, 1280, 857, 549, 59, 23, "Regular", C.muted, page.photoUrl);
    t(page.items[0][1], 1280, 930, 550, 55, 29, "Bold");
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
    box(84, 828, 1752, 128, C.pale, 20);
    icon("circle-check", 111, 863, 49);
    t(page.body, 179, 857, 1610, 92, 38, "Regular", C.body);
  }

  if (page.kind === "metrics") {
    const cols = [110, 479, 1118];
    box(84, 222, 1752, 78, C.ink, 15);
    ["Что смотрим", "Что есть сейчас", "Цель проекта"].forEach((head, i) =>
      t(head, cols[i], 239, [360, 610, 660][i], 54, 39, "Bold", C.white));
    page.items.forEach(([place, before, target], i) => {
      const y = 322 + i * 181;
      box(84, y, 1752, 147, i % 2 ? "E6EFF8" : C.pale, 18);
      t(place, cols[0], y + 32, 330, 100, 35, "Bold", C.blue);
      paragraph(before, cols[1], y + 30, 566, 109, 37);
      t(target, cols[2], y + 30, 655, 112, 37, "Bold");
    });
    paragraph(page.body, 84, 888, 1740, 105, 35);
  }

  return { title: page.title, art };
});
