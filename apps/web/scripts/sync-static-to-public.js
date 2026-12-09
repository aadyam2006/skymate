const fs = require("fs");
const path = require("path");

const appRoot = path.resolve(__dirname, "..");
const publicRoot = path.join(appRoot, "public");
const files = ["index.html", "app.js", "sw.js", "styles.css", "manifest.json", "favicon.png"];
const directories = ["icons", ".well-known", "images", "vendor"];

fs.mkdirSync(publicRoot, { recursive: true });

for (const file of files) {
  const source = path.join(appRoot, file);
  if (fs.existsSync(source)) {
    fs.copyFileSync(source, path.join(publicRoot, file));
  }
}

for (const directory of directories) {
  const source = path.join(appRoot, directory);
  if (fs.existsSync(source)) {
    fs.cpSync(source, path.join(publicRoot, directory), { recursive: true, force: true });
  }
}
