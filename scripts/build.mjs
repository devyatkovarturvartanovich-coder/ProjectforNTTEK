import { readFile, writeFile } from "node:fs/promises";

const file = name => new URL("../" + name, import.meta.url);
const html = await readFile(file("app.html"), "utf8");
const css = await readFile(file("styles.css"), "utf8");
const stylesheet = '  <link rel="stylesheet" href="./styles.css">';
if (!html.includes(stylesheet)) {
  throw new Error("Missing stylesheet link in app.html");
}
const standalone = html.replace(stylesheet, "  <style>\n" + css.trimEnd() + "\n  </style>");
if (process.argv.includes("--check")) {
  if (standalone !== await readFile(file("index.html"), "utf8")) {
    throw new Error("index.html must be regenerated with node scripts/build.mjs");
  }
} else {
  await writeFile(file("index.html"), standalone);
}
