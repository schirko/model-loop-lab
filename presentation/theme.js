// Writes the deck's own theme into the PowerPoint file after pptxgenjs saves it.
//
// pptxgenjs sets the two theme fonts but always writes Office's default color palette, so
// every "scheme color" on the slides (C.accent1 and so on) would show as Office blue and
// orange. This step opens the saved .pptx (a zip of XML files), replaces the color scheme in
// ppt/theme/theme1.xml with THEME.colors from build_deck.js, names the theme, and fixes one
// chart-axis setting pptxgenjs writes in a form PowerPoint offers to "repair".
//
// Kept in the project (E-036) so the deck can be rebuilt with only Node and npm packages.
const fs = require("fs");
const JSZip = require("jszip");

const SLOTS = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4",
               "accent5", "accent6", "hlink", "folHlink"];

function escapeAttr(text) {
  return String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

async function applyTheme(deckPath, theme) {
  for (const slot of SLOTS) {
    if (!/^[0-9A-Fa-f]{6}$/.test(String(theme.colors[slot]))) {
      throw new Error(`THEME.colors.${slot} must be six hex digits without "#"`);
    }
  }
  const zip = await JSZip.loadAsync(fs.readFileSync(deckPath));
  const part = "ppt/theme/theme1.xml";
  const name = escapeAttr(theme.name);
  const scheme = `<a:clrScheme name="${name}">` +
    SLOTS.map((s) => `<a:${s}><a:srgbClr val="${theme.colors[s].toUpperCase()}"/></a:${s}>`).join("") +
    "</a:clrScheme>";
  let xml = await zip.file(part).async("string");
  xml = xml.replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => scheme)
           .replace(/(<a:(?:theme|fontScheme)\b[^>]*?\bname=")[^"]*"/g, (_, start) => `${start}${name}"`);
  if (!xml.includes(scheme)) throw new Error(`${part} has no color scheme to replace`);
  zip.file(part, xml);

  for (const file of Object.keys(zip.files)) {
    const entry = zip.files[file];
    if (entry.dir) { delete zip.files[file]; continue; }          // folder entries are not parts
    if (!file.endsWith(".xml")) continue;
    const text = await entry.async("string");
    const bad = text.match(/<a:srgbClr val="(?![0-9A-Fa-f]{6}")([^"]*)"/);
    if (bad) throw new Error(`${file}: color "${bad[1]}" is not hex; a scheme color went to a hex-only option`);
    if (text.includes('<c:crossesAt val="autoZero"/>')) {
      zip.file(file, text.split('<c:crossesAt val="autoZero"/>').join('<c:crosses val="autoZero"/>'));
    }
  }
  fs.writeFileSync(deckPath, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

module.exports = { applyTheme };
