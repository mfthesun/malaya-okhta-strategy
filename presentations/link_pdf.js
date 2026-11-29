// LibreOffice сохраняет ссылки на источники, но теряет переходы с фигур PowerPoint.
const fs = require("fs");
const { PDFDocument, PDFName, PDFArray } = require("pdf-lib");
const scenes = require("./layout");

async function main() {
  const [, , input, output] = process.argv;
  const pdf = await PDFDocument.load(fs.readFileSync(input));
  const pages = pdf.getPages();
  if (pages.length !== scenes.length) throw new Error("Число страниц PDF не совпадает со сценарием.");

  pages.forEach((page, i) => {
    const sx = page.getWidth() / 1920;
    const sy = page.getHeight() / 1080;
    const key = PDFName.of("Annots");
    const annotations = page.node.lookupMaybe(key, PDFArray) || pdf.context.obj([]);
    for (const { x, y, w, h, link } of scenes[i].art.filter((node) => typeof node.link === "number")) {
      const nav = pdf.context.obj({
        Type: "Annot", Subtype: "Link", Border: [0, 0, 0],
        Rect: [(x - 52) * sx, (1080 - y - h - 10) * sy, (x + w + 8) * sx, (1080 - y + 10) * sy],
        Dest: [pages[link - 1].ref, "Fit"],
      });
      annotations.push(pdf.context.register(nav));
    }
    if (annotations.size()) page.node.set(key, annotations);
  });
  fs.writeFileSync(output, await pdf.save({ useObjectStreams: false }));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
