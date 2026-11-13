// Generates the line-drawn SVG illustrations (sheaf, parade), currently
// replaced by placeholders on the pages. Logo-based images (logo, favicon,
// wheat-<color>.png icons) come from tools/process-logo.py.
// Usage: node tools/generate-illustrations.mjs
import { writeFileSync, mkdirSync } from "node:fs";
import { fileURLToPath } from "node:url";

const OUT_DIR = fileURLToPath(new URL("../assets/img/", import.meta.url));
mkdirSync(OUT_DIR, { recursive: true });

// Rainbow colours in flag order (keep in sync with tokens.css)
const RAINBOW = {
  red: "#E5483B",
  orange: "#FF7A30",
  yellow: "#FFDD2E",
  green: "#19A462",
  blue: "#2F5DB8",
  purple: "#7B55B0",
  pink: "#FF4FAE",
};
const PRIDE = Object.values(RAINBOW);
const INK = "#1D1823";

const r = (n) => +n.toFixed(1);

// A line-drawn wheat ear: stem, 7 pairs of grains, awns
function wheat(x0, y0, len, angle, color, s, w) {
  const d = [`M0 0 Q ${r(len * 0.05)} ${r(-len * 0.5)} 0 ${-len}`];
  const awns = [];
  for (let i = 0; i < 7; i++) {
    const y = -len + 22 * s + i * 11 * s;
    for (const k of [-1, 1]) {
      d.push(`M0 ${r(y)} Q ${r(k * 13 * s)} ${r(y - 3 * s)} ${r(k * 9 * s)} ${r(y - 18 * s)} Q ${r(k * 2 * s)} ${r(y - 12 * s)} 0 ${r(y)}`);
      awns.push(`M${r(k * 9 * s)} ${r(y - 18 * s)} L ${r(k * 17 * s)} ${r(y - 40 * s)}`);
    }
  }
  awns.push(`M0 ${r(-len + 10 * s)} L 0 ${r(-len - 22 * s)}`);
  return `<g transform="translate(${x0} ${y0}) rotate(${angle})" fill="none" stroke="${color}" stroke-linecap="round" stroke-linejoin="round">` +
    `<path d="${d.join(" ")}" stroke-width="${w}"/><path d="${awns.join(" ")}" stroke-width="${r(w * 0.5)}"/></g>`;
}

const svg = (viewBox, content) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${viewBox}" aria-hidden="true">${content}</svg>\n`;

function write(name, content) {
  writeFileSync(OUT_DIR + name, content);
  console.log("✓ assets/img/" + name);
}

// Rainbow sheaf for the top of the home page
const angles = [-30, -20, -10, 0, 10, 20, 30];
const lengths = [270, 300, 320, 335, 320, 300, 270];
write("sheaf.svg", svg("0 0 380 440",
  PRIDE.map((c, i) => wheat(190, 430, lengths[i], angles[i], c, 1.15, 3.2)).join("") +
  `<path d="M168 372 L 212 372 M168 380 L 212 380" stroke="${INK}" stroke-width="4" stroke-linecap="round"/>`));

// Parade: ears marching behind a flag
let parade = "";
for (let i = 0; i < 9; i++) parade += wheat(30 + i * 50, 360 - (i % 2) * 8, 190 + (i % 3) * 30, -6 + (i % 3) * 5, PRIDE[i % 7], 0.95, 3);
parade += `<path d="M400 30 L 400 140" stroke="${INK}" stroke-width="4"/>`;
parade += PRIDE.map((c, i) => `<rect x="404" y="${30 + i * 9}" width="54" height="9" fill="${c}"/>`).join("");
write("parade.svg", svg("0 0 460 380", parade));
