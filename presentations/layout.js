const deck = require("./deck.json");

const C = {
  paper: "FAFBFC", white: "FFFFFF", ink: "14283E", body: "253C55", blue: "144D99",
  pale: "E9F0F9", rule: "C6D3E2", muted: "465D75", river: "0755B4",
  amber: "914D20", green: "30714D", greenPale: "E5F1E8", amberPale: "F3E8D9"
};

module.exports = deck.map((page, index) => {
  const art = [];
  const t = (value, x, y, w, h, size, weight = "Regular", color = C.ink) =>
    art.push({ type: "text", value, x, y, w, h, size, weight, color });
  const box = (x, y, w, h, color) => art.push({ type: "box", x, y, w, h, color });
  const line = (x, y, x2, y2, color = C.rule, width = 2) =>
    art.push({ type: "line", x, y, x2, y2, color, width });
  const image = (asset, x, y, w, h, mode = "FIT") =>
    art.push({ type: "image", asset, x, y, w, h, mode });
  const icon = (name, x, y, size, color = C.blue) =>
    art.push({ type: "icon", name, x, y, size, color });
  const dot = (x, y, size, color) => art.push({ type: "dot", x, y, size, color });
  const paragraph = (value, x, y, w, h, size = 42) => t(value, x, y, w, h, size, "Regular", C.body);

  if (page.kind === "cover" || page.kind === "closing") {
    box(0, 0, 1920, 1080, C.ink);
    image(page.asset, 960, 0, 960, 1080, "FILL");
    if (page.kind === "cover") {
      t(page.title, 84, 76, 805, 122, 96, "Bold", C.white);
      line(84, 219, 874, 219, "8BBDEB", 3);
      t(page.lead, 84, 263, 840, 395, 108, "Bold", C.white);
      t(page.body, 84, 728, 800, 150, 43, "Regular", "D7E5F4");
    } else {
      t(page.title, 84, 76, 840, 290, 116, "Bold", C.white);
      t(page.lead, 84, 391, 805, 70, 42, "Bold", "B8D8FC");
      page.items.forEach(([glyph, title], i) => {
        const y = 519 + 113 * i;
        icon(glyph, 86, y + 3, 46, "A7D2FC");
        t(title, 157, y, 715, 74, 39, "Regular", C.white);
        line(84, y + 77, 875, y + 77, "526E8A");
      });
    }
    t(page.source, 84, 983, 836, 72, 23, "Regular", "D7E5F4");
    return { title: page.title, art };
  }

  box(0, 0, 1920, 1080, C.paper);
  t(page.title, 84, 55, 1538, 145, page.title.length > 43 ? 59 : 74, "Bold");
  image("itmo.png", 1694, 59, 142, 57);
  line(84, 1013, 1836, 1013);
  t(page.source, 84, 1030, 1705, 35, 23, "Regular", C.muted);
  t(String(index + 1).padStart(2, "0"), 1790, 1028, 46, 37, 25, "Bold", C.blue);

  function mapFrame() {
    image(page.asset, 84, 211, 1120, 784);
    line(1242, 212, 1242, 991);
  }

  if (page.kind === "locator") {
    mapFrame();
    t(page.lead, 1281, 231, 554, 69, 52, "Bold", C.blue);
    paragraph(page.body, 1281, 320, 550, 292, 42);
    page.items.forEach(([glyph, head, body], i) => {
      const y = 636 + i * 170;
      line(1281, y - 18, 1835, y - 18);
      icon(glyph, 1281, y, 40);
      t(head, 1337, y - 4, 493, 47, 36, "Bold");
      paragraph(body, 1337, y + 50, 495, 124, 31);
    });
  }

  if (page.kind === "photos") {
    paragraph(page.lead, 84, 204, 1630, 110, 39);
    page.items.forEach(([asset, head, body], i) => {
      const x = 84 + i * 596;
      image(asset, x, 354, 560, 420, "FILL");
      t(head, x, 802, 560, 58, 35, "Bold");
      paragraph(body, x, 868, 540, 101, 32);
    });
  }

  if (page.kind === "bars" || page.kind === "compare") {
    const counts = page.kind === "bars";
    const x = 105, width = 1000, top = 260;
    const scale = counts ? page.scale : 1000;
    const ticks = counts ? page.ticks : [0, 250, 500, 750, 1000];
    const last = counts ? 837 : 786;
    for (const mark of ticks) {
      const tx = x + width * mark / scale;
      line(tx, top + 52, tx, last);
      t(String(mark), tx - 2, last + 18, 96, 46, 30, "Regular", C.muted);
    }
    t(counts ? "Число домов" : "Длина пути, м", x, top, 510, 48, 32, "Bold", C.muted);
    page.items.forEach(([label, value], i) => {
      const y = top + 106 + i * (counts ? 118 : 208);
      const barWidth = width * parseInt(value, 10) / scale;
      const color = i === (counts ? 1 : 0) ? C.blue : "6989B0";
      t(label, x + 12, y - 4, 720, 49, 34, "Bold");
      box(x, y + 49, barWidth, 44, color);
      const inside = barWidth > 850;
      t(value, x + barWidth + (inside ? -112 : 15), y + 51, 107, 42, 34, "Bold", inside ? C.white : C.ink);
    });
    line(1224, top, 1224, 919);
    icon(counts ? "building-2" : "footprints", 1281, top + 12, 62);
    t(page.lead, 1281, top + 118, 540, counts ? 90 : 296, counts ? 70 : 47, "Bold", C.blue);
    paragraph(page.body, 1281, top + (counts ? 250 : 429), 530, 230, 38);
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

  if (page.kind === "connections" || page.kind === "program") {
    const route = page.kind === "connections";
    paragraph(page.lead, 84, 220, 1630, 109, 40);
    if (route) {
      line(142, 502, 1360, 502, C.river, 8);
    }
    page.items.forEach(([glyph, head, body], i) => {
      const x = 84 + 596 * i;
      const color = i === 2 ? C.green : C.blue;
      if (!route) box(x, 417, 560, 387, i === 2 ? C.greenPale : C.pale);
      dot(x + 22, 447, 114, color);
      icon(glyph, x + 48, 473, 62, C.white);
      t(head, x + 24, 600, 510, 59, 48, "Bold");
      paragraph(body, x + 24, 674, 510, 123, 37);
    });
    line(84, 858, 1836, 858);
    paragraph(page.body, 84, 887, 1705, 88, 37);
  }

  if (page.kind === "population") {
    const left = 100, width = 1010;
    t("Число жителей МО Малая Охта", left, 262, 1000, 66, 47, "Bold");
    const chartY = 748, chartHeight = 355, scale = 50000;
    for (const tick of [0, 25000, 50000]) {
      const x = left + width * tick / scale;
      line(x, chartY - chartHeight, x, chartY + 12);
      t(tick === 0 ? "0" : String(tick / 1000) + " тыс.", x - (tick ? 38 : 0), chartY + 26, 120, 50, 30, "Regular", C.muted);
    }
    page.items.forEach(([year, value], i) => {
      const y = 426 + i * 148;
      const w = width * Number(value.replaceAll(" ", "")) / scale;
      t(year, left + 13, y - 48, 510, 47, 34, "Bold");
      box(left, y, w, 71, i === 0 ? "547AA9" : C.blue);
      t(value, left + w - 235, y + 5, 210, 62, 48, "Bold", C.white);
    });
    line(1200, 242, 1200, 928);
    icon("building-2", 1260, 258, 78);
    t(page.lead, 1260, 371, 552, 233, 50, "Bold");
    paragraph(page.body, 1260, 643, 552, 248, 38);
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

  if (page.kind === "flow") {
    paragraph(page.lead, 84, 212, 1475, 150, 47);
    const [origin, ...destinations] = page.items;
    const stationX = 1040;
    line(760, 563, 940, 563, C.blue, 5);
    line(940, 448, 940, 758, C.blue, 5);
    line(940, 448, stationX + 37, 448, C.blue, 5);
    line(940, 758, stationX + 37, 758, C.blue, 5);

    dot(84, 508, 106, C.blue);
    icon(origin[0], 106, 530, 62, C.white);
    t(origin[1], 216, 520, 525, 85, 65, "Bold");
    paragraph(origin[2], 84, 661, 670, 170, 43);

    destinations.forEach(([glyph, head, body], i) => {
      const y = 402 + i * 310, color = i === 0 ? C.blue : C.green;
      dot(stationX, y, 90, color);
      icon(glyph, stationX + 19, y + 19, 52, C.white);
      t(head, stationX + 120, y - 14, 650, 83, 58, "Bold", color);
      paragraph(body, stationX + 120, y + 83, 675, 140, 41);
    });
  }

  if (page.kind === "routes") {
    mapFrame();
    page.items.forEach(([value, head, body], i) => {
      const y = 225 + i * 255, color = i === 2 ? C.amber : C.blue;
      if (i) line(1280, y - 22, 1834, y - 22);
      t(value, 1280, y, 550, 80, 68, "Bold", color);
      t(head, 1280, y + 89, 550, 54, 40, "Bold");
      paragraph(body, 1280, y + 148, 550, 99, 34);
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
      const y = 430 + i * 177;
      line(1270, y - 14, 1837, y - 14);
      icon(glyph, 1270, y, 40);
      t(head, 1323, y, 510, 53, 34, "Bold");
      paragraph(body, 1323, y + 56, 510, 108, 34);
    });
  }

  if (page.kind === "library") {
    mapFrame();
    icon("map-pin", 1280, 243, 49);
    t(page.lead, 1345, 246, 480, 120, 42, "Bold", C.blue);
    paragraph(page.body, 1280, 391, 552, 244, 42);
    page.items.forEach(([glyph, head], i) => {
      const y = 684 + i * 128;
      line(1280, y - 14, 1835, y - 14);
      icon(glyph, 1280, y + 13, 43);
      t(head, 1340, y + 14, 485, 99, 38, "Bold");
    });
  }

  if (page.kind === "precedents") {
    box(84, 218, 1752, 77, C.ink);
    t("Что сработало", 155, 235, 715, 54, 38, "Bold", C.white);
    t("Как применить на Малой Охте", 1010, 235, 762, 54, 38, "Bold", C.white);
    page.items.forEach(([glyph, place, method, application], i) => {
      const y = 331 + i * 315;
      icon(glyph, 106, y + 13, 64);
      t(place, 192, y, 678, 119, 51, "Bold", C.blue);
      paragraph(method, 192, y + 151, 654, 125, 43);
      icon("arrow-right", 894, y + 87, 60);
      paragraph(application, 1010, y + 63, 762, 212, 46);
      line(84, y + 292, 1836, y + 292);
    });
  }

  if (page.kind === "matrix") {
    const xs = [102, 364, 1020];
    box(84, 214, 1752, 75, C.ink);
    ["Где работаем", "Кто отвечает", "Первый шаг"].forEach((meta, i) =>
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
