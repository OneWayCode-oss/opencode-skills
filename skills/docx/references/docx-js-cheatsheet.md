# docx-js cheatsheet (npm `docx` v9)

Run scripts with the bundled module:

```bash
NODE_PATH="$HOME/opencode-custom/skills/docx/node_modules" node script.js
```

## Full working example

```js
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  Header, Footer, PageNumber, VerticalAlign, ImageRun, PageBreak,
  LevelFormat, TableOfContents, convertInchesToTwip,
} = require("docx");

const doc = new Document({
  styles: {
    default: {
      document: { run: { font: "Times New Roman", size: 24 } }, // 12 pt = 24 half-points
      heading1: {
        run: { font: "Arial", size: 32, bold: true, color: "1F3864" },
        paragraph: { spacing: { before: 240, after: 120 }, keepNext: true },
      },
      heading2: {
        run: { font: "Arial", size: 28, bold: true },
        paragraph: { spacing: { before: 180, after: 80 }, keepNext: true },
      },
    },
  },
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [
          {
            level: 0,
            format: LevelFormat.BULLET,
            text: "\u2022",
            alignment: AlignmentType.LEFT,
            style: { paragraph: { indent: { left: 720, hanging: 360 } } },
          },
        ],
      },
    ],
  },
  sections: [
    {
      properties: {
        page: {
          margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 },
        },
      },
      headers: {
        default: new Header({
          children: [new Paragraph({ text: "Название организации" })],
        }),
      },
      footers: {
        default: new Footer({
          children: [
            new Paragraph({
              alignment: AlignmentType.CENTER,
              children: [
                new TextRun("Стр. "),
                new TextRun({ children: [PageNumber.CURRENT] }),
              ],
            }),
          ],
        }),
      },
      children: [
        new Paragraph({ text: "Название документа", heading: HeadingLevel.TITLE }),
        new Paragraph({ text: "Раздел 1", heading: HeadingLevel.HEADING_1 }),
        new Paragraph({
          children: [
            new TextRun({ text: "Жирный", bold: true }),
            new TextRun(" обычный "),
            new TextRun({ text: "курсив", italics: true }),
          ],
        }),
        new Paragraph({
          text: "Пункт списка",
          numbering: { reference: "bullets", level: 0 },
        }),
        new Table({
          width: { size: 9000, type: WidthType.DXA },
          columnWidths: [4500, 4500],
          rows: [
            new TableRow({
              children: [
                new TableCell({
                  width: { size: 4500, type: WidthType.DXA },
                  shading: { fill: "D9E2F3", type: ShadingType.CLEAR },
                  verticalAlign: VerticalAlign.CENTER,
                  children: [new Paragraph("Заголовок A")],
                }),
                new TableCell({
                  width: { size: 4500, type: WidthType.DXA },
                  children: [new Paragraph("Заголовок B")],
                }),
              ],
            }),
          ],
        }),
        new Paragraph({ children: [new PageBreak()] }),
    ],
  }],
});

Packer.toBuffer(doc).then((buf) => fs.writeFileSync("out.docx", buf));
```

## Other useful snippets

- **TOC** (headings must use `HeadingLevel.*`): `new Paragraph({ children: [new TableOfContents("Оглавление", { hyperlink: true, headingStyleRange: "1-3" })] })`
- **Image**:
  ```js
  new Paragraph({
    children: [
      new ImageRun({
        type: "png", // "jpg" | "png" | "gif" | "bmp" | "svg" (with fallback)
        data: fs.readFileSync("image.png"),
        transformation: { width: 400, height: 300 },
      }),
    ],
  })
  ```
- **Landscape section**: `properties: { page: { size: { width: 11906, height: 16838 }, orientation: PageOrientation.LANDSCAPE } }` — pass portrait dimensions; docx-js swaps them.
- **Numbered list**: copy the `numbering` block with `format: LevelFormat.DECIMAL`, `text: "%1."`, then use `numbering: { reference: "numbers", level: 0 }`.
- **Paragraph border** (horizontal rule): `border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "999999", space: 1 } }` in paragraph options.
