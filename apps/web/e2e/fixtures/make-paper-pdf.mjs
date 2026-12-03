// Writes paper-2q.pdf: a one-page PDF with a real text layer (Helvetica) holding a made-up 2-question paper.
// Used by e2e/add-paper.spec.ts to drive the "Read from the PDF text" path. Run: node e2e/fixtures/make-paper-pdf.mjs
import { writeFileSync } from "node:fs";

const LINES = [
  "Shri G. S. Institute of Technology and Science, Indore",
  "ME46018 Sample Vehicle Engineering",
  "MST-I August 2024",
  "Q1 (a) Explain the role of a ladder frame in a vehicle chassis. 7",
  "Q2 (a) Describe the Ackerman principle of steering with a neat sketch. 8",
];

const esc = (s) => s.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
const stream = LINES.map((l, i) => `BT /F1 12 Tf 50 ${780 - i * 24} Td (${esc(l)}) Tj ET`).join("\n");

const objects = [
  "<< /Type /Catalog /Pages 2 0 R >>",
  "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
  "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
  `<< /Length ${Buffer.byteLength(stream, "latin1")} >>\nstream\n${stream}\nendstream`,
  "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
];

let out = "%PDF-1.4\n";
const offsets = [];
objects.forEach((body, i) => {
  offsets.push(Buffer.byteLength(out, "latin1"));
  out += `${i + 1} 0 obj\n${body}\nendobj\n`;
});
const xref = Buffer.byteLength(out, "latin1");
out += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
for (const o of offsets) out += `${String(o).padStart(10, "0")} 00000 n \n`;
out += `trailer\n<< /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`;

writeFileSync(new URL("./paper-2q.pdf", import.meta.url), out, "latin1");
console.log("wrote paper-2q.pdf", Buffer.byteLength(out, "latin1"), "bytes");
