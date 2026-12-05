const deck = require("./deck.json");

const C = {
  paper: "F4F8FD", white: "FFFFFF", ink: "14283E", body: "253C55", blue: "144D99",
  pale: "E9F0F9", rule: "C6D3E2", muted: "465D75", river: "0755B4",
  amber: "914D20", green: "30714D", greenPale: "E5F1E8", amberPale: "F3E8D9"
};

const tabs = ["Район", "Диагностика", "Концепция", "Мероприятия", "Реализация"];
const tabStarts = [
  deck.findIndex((page) => page.kind === "locator") + 1,
  deck.findIndex((page) => page.section === 1) + 1,
  deck.findIndex((page) => page.section === 2) + 1,
  deck.findIndex((page) => page.section === 3) + 1,
  deck.findIndex((page) => page.section === 4) + 1,
];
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
    art.push({ type: "image", asset, x, y, w, h, mode, radius: asset.endsWith(".jpg") ? 24 : 0 });
  const icon = (name, x, y, size, color = C.blue) =>
    art.push({ type: "icon", name, x, y, size, color });
  const dot = (x, y, size, color) => art.push({ type: "dot", x, y, size, color });
  const paragraph = (value, x, y, w, h, size = 42) => t(value, x, y, w, h, size, "Regular", C.body);

  const iconText = (glyph, head, body, x, y, width, headSize, bodySize, gap) => {
    icon(glyph, x, y + 3, 36);
    t(head, x + 55, y, width - 55, gap, headSize, "Bold");
    paragraph(body, x + 55, y + gap, width - 55, 110, bodySize);
  };

  if (page.kind === "cover") {
    box(0, 0, 1920, 1080, C.ink);
    t(page.title, 84, 72, 1610, 152, 118, "Bold", C.white);
    icon("project-mark", 1690, 92, 116, "A9D5F4");
    image(page.asset, 84, 249, 1752, 692, "FILL");
    t(page.body, 86, 982, 833, 64, 37, "Regular", "D7E5F4");
    t(page.source, 955, 997, 881, 45, 22, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  if (page.kind === "closing") {
    box(0, 0, 1920, 1080, C.ink);
    image(page.asset, 1010, 0, 910, 1080, "FILL");
    t(page.title, 84, 76, 860, 220, 92, "Bold", C.white);
    t(page.lead, 84, 318, 850, 130, 36, "Bold", "B8D8FC");
    page.items.forEach(([glyph, title], i) => {
      const y = 505 + 115 * i;
      icon(glyph, 86, y + 3, 46, "A7D2FC");
      t(title, 157, y, 784, 79, 36, "Regular", C.white);
      line(84, y + 88, 943, y + 88, "526E8A");
    });
    icon("project-mark", 876, 942, 58, "A9D5F4");
    t(page.source, 84, 983, 770, 72, 23, "Regular", "D7E5F4", page.url);
    return { title: page.title, art };
  }

  box(0, 0, 1920, 1080, C.paper);
  tabs.forEach((section, i) => {
    const x = 84 + i * 286;
    const active = i === page.section;
    if (active) box(x, 20, 267, 61, "DFEBF9", 20);
    const color = active ? C.blue : C.muted;
    icon(tabIcons[i], x + 13, 36, 28, color);
    t(section, x + 57, 33, 208, 39, 28, active ? "Bold" : "Regular", color, tabStarts[i]);
  });
  const titleSize = page.title.length > 60 ? 46 : page.title.length > 52 ? 50 : page.title.length > 40 ? 54 : 60;
  const titleY = 103 + Math.round((60 - titleSize) * 0.45);
  t(page.title, 84, titleY, 1750, 95, titleSize, "Bold");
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
      iconText(glyph, head, body, 1281, y, 552, 33, 31, 51);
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
      iconText(glyph, head, body, 1280, y, 552, 34, 31, 55);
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

  if (page.kind === "mark") {
    box(84, 225, 900, 730, C.pale, 24);
    icon("project-mark", 144, 431, 246);
    t("Малая\nОхта", 435, 432, 470, 270, 107, "Bold", C.blue);
    t(page.lead, 1060, 424, 718, 76, 48, "Bold", C.blue);
    paragraph(page.body, 1060, 523, 718, 251, 43);
  }

  if (page.kind === "yard-axon") {
    t("Существующий двор", 84, 224, 515, 57, 35, "Bold");
    t("Предложение", 682, 224, 515, 57, 35, "Bold", C.blue);
    t("Место для игр и отдыха", 1290, 224, 540, 57, 33, "Bold", C.blue);
    image(page.asset, 84, 310, 1198, 415, "FILL");
    image(page.detail, 1290, 291, 546, 534, "FILL");
    paragraph(page.body, 84, 894, 1710, 85, 35);
  }

  if (page.kind === "neva-axon") {
    [["Где на набережной", page.photo], ["Размещение на тротуаре", page.asset],
      ["Опора и указатель", page.detail]].forEach(([head, visual], i) => {
      const x = 84 + 595 * i;
      t(head, x, 222, 550, 58, 33, "Bold", i === 0 ? C.ink : C.blue);
      image(visual, x, 286, 560, 535, "FILL");
    });
    page.items.forEach(([number, head, body], i) => {
      const x = 84 + 893 * i;
      dot(x, 870, 46, C.ink);
      t(number, x + 14, 876, 27, 36, 28, "Bold", C.white);
      t(head, x + 63, 866, 783, 42, 34, "Bold");
      paragraph(body, x + 63, 917, 783, 76, 29);
    });
  }

  if (page.kind === "shore-axon") {
    image(page.asset, 84, 224, 1135, 727, "FILL");
    t(page.lead, 1280, 239, 547, 110, 42, "Bold", C.blue);
    page.items.forEach(([number, head, body], i) => {
      const y = 418 + 219 * i;
      dot(1280, y + 2, 46, C.ink);
      t(number, 1294, y + 7, 27, 38, 28, "Bold", C.white);
      t(head, 1347, y, 474, 53, 35, "Bold");
      paragraph(body, 1347, y + 65, 474, 138, 33);
    });
  }

  if (page.kind === "yard-render") {
    t("Существующий двор", 84, 223, 650, 61, 39, "Bold");
    image(page.asset, 84, 288, 650, 574, "FILL");
    t("Проектный вид с дорожки", 777, 223, 1055, 61, 39, "Bold", C.blue);
    image(page.proposal, 777, 288, 1059, 574, "FILL");
    t(page.lead, 84, 904, 1725, 89, 35, "Bold");
  }

  if (page.kind === "shore-render") {
    [["Дорожки на аэрофотосъемке", page.asset], ["Как может выглядеть покрытие", page.proposal]].forEach(([head, photo], i) => {
      const x = 84 + i * 893;
      t(head, x, 216, 848, 65, 38, "Bold", i ? C.blue : C.ink);
      image(photo, x, 287, 846, 597, "FILL");
    });
    t(page.lead, 84, 911, 1730, 80, 35, "Bold");
  }

  if (["shore", "neva"].includes(page.kind)) {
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
    line(125, 857, 1796, 857, C.rule, 3);
    [["book-open", "Четыре недели"], ["users", "Занятия в двух форматах"], ["circle-check", "Общая встреча"]]
      .forEach(([glyph, label], i) => {
        const x = 84 + i * 595;
        box(x, 825, 550, 105, C.white, 22);
        icon(glyph, x + 23, 857, 35);
        t(label, x + 77, 852, 451, 65, 34, "Bold");
      });
  }

  if (page.kind === "modules") {
    mapFrame();
    page.items.forEach(([glyph, head, body], i) => {
      const y = 235 + i * 185;
      if (i) line(1281, y - 18, 1834, y - 18);
      iconText(glyph, head, body, 1280, y, 552, 36, 35, 63);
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
      iconText(glyph, head, body, 1281, y, 552, 34, 32, 55);
    });
  }

  if (page.kind === "elements") {
    page.items.forEach(([asset, head, body], i) => {
      const x = 84 + 594 * i;
      image(asset, x, 222, 550, 551, "FILL");
      t(head, x, 803, 549, 59, 42, "Bold", C.blue);
      paragraph(body, x, 873, 528, 115, 34);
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
    const xs = [110, 480, 1080];
    const ws = [345, 575, 730];
    const headers = page.columns || ["Площадка", "Заказчик и правовой контур", "Проектное решение"];
    box(84, 214, 1752, 72, C.ink, 22);
    headers.forEach((meta, i) =>
      t(meta, xs[i], 232, ws[i], 44, 30, "Bold", C.white));
    page.items.forEach(([glyph, place, owner, action], i) => {
      const y = 298 + i * 224;
      box(84, y, 1752, 210, i % 2 === 0 ? C.pale : "E1EAF5", 22);
      icon(glyph, xs[0], y + 26, 42);
      t(place, xs[0], y + 82, ws[0], 110, 29, "Bold", C.blue);
      t(owner, xs[1], y + 28, ws[1], 165, 30, "Bold");
      paragraph(action, xs[2], y + 28, ws[2], 165, 28);
    });
  }

  if (page.kind === "timeline") {
    line(149, 368, 1734, 368, C.blue, 5);
    page.items.forEach(([date, head, body], i) => {
      const x = 84 + i * 596;
      t(date, x, 248, 540, 76, 54, "Bold", C.blue);
      dot(x + 48, 351, 34, C.blue);
      t(head, x, 418, 540, 68, 46, "Bold");
      paragraph(body, x, 494, 528, 310, 32);
    });
    box(84, 834, 1752, 132, C.pale, 20);
    icon("circle-check", 111, 874, 49);
    t(page.body, 179, 856, 1620, 96, 30, "Regular", C.body);
  }

  if (page.kind === "metrics" || page.kind === "table4") {
    const cols = [110, 505, 1140];
    const ws = [370, 610, 670];
    const headers = page.columns || ["Пилотный узел", "Исходное состояние", "Целевой результат 2029"];
    box(84, 222, 1752, 72, C.ink, 15);
    headers.forEach((head, i) =>
      t(head, cols[i], 240, ws[i], 44, 30, "Bold", C.white));
    page.items.forEach(([place, before, target], i) => {
      const y = 306 + i * 148;
      box(84, y, 1752, 138, i % 2 ? "E6EFF8" : C.pale, 18);
      t(place, cols[0], y + 18, ws[0], 110, 28, "Bold", C.blue);
      paragraph(before, cols[1], y + 18, ws[1], 110, 27);
      t(target, cols[2], y + 18, ws[2], 110, 27, "Bold");
    });
    if (page.body) paragraph(page.body, 84, 912, 1752, 84, 29);
  }

  if (page.kind === "strategy-core") {
    box(84, 218, 1752, 186, C.ink, 22);
    t(page.lead, 120, 240, 1680, 56, 42, "Bold", C.white);
    t(page.body, 120, 304, 1680, 88, 31, "Regular", "D7E5F4");
    page.items.forEach(([glyph, head, body], i) => {
      const col = i % 2;
      const row = Math.floor(i / 2);
      const x = 84 + col * 894;
      const y = 430 + row * 282;
      box(x, y, 858, 258, i === 3 ? C.greenPale : C.pale, 20);
      icon(glyph, x + 32, y + 30, 44, i === 3 ? C.green : C.blue);
      t(head, x + 94, y + 32, 730, 52, 36, "Bold", i === 3 ? C.green : C.blue);
      paragraph(body, x + 32, y + 98, 790, 140, 31);
    });
  }

  return { title: page.title, art };
});
