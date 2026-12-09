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

// Keep the searchable country and Indian-region directory in sync across web
// and mobile builds. The catalog is an index; it does not imply guide coverage.
const destinationCatalog = path.resolve(appRoot, "../../shared/destination-catalog.json");
if (fs.existsSync(destinationCatalog)) {
  fs.copyFileSync(destinationCatalog, path.join(publicRoot, "destination-catalog.json"));
  const mobileCatalog = path.resolve(appRoot, "../mobile/assets/destination_catalog.json");
  fs.copyFileSync(destinationCatalog, mobileCatalog);
}

for (const directory of directories) {
  const source = path.join(appRoot, directory);
  if (fs.existsSync(source)) {
    fs.cpSync(source, path.join(publicRoot, directory), { recursive: true, force: true });
  }
}

// Publish the shared destination packs as the website's canonical guide data.
const sharedPackagesRoot = path.resolve(appRoot, "../../shared/packages");
const publicPackagesRoot = path.join(publicRoot, "packages");
const packageFiles = [];
const guideImageFiles = new Set();
if (fs.existsSync(sharedPackagesRoot)) {
  fs.mkdirSync(publicPackagesRoot, { recursive: true });
  for (const city of fs.readdirSync(sharedPackagesRoot, { withFileTypes: true })) {
    if (!city.isDirectory()) continue;
    const cityRoot = path.join(sharedPackagesRoot, city.name);
    for (const file of fs.readdirSync(cityRoot)) {
      if (!file.endsWith(".json")) continue;
      const source = path.join(cityRoot, file);
      const target = path.join(publicPackagesRoot, file);
      fs.copyFileSync(source, target);
      packageFiles.push(`./packages/${file}`);
      const pack = JSON.parse(fs.readFileSync(source, "utf8"));
      for (const section of ["landmarks", "foods"]) {
        for (const item of pack[section] || []) {
          const imageAsset = item.image_asset;
          if (imageAsset) {
            const imageName = path.basename(imageAsset.replaceAll("\\", "/"));
            guideImageFiles.add(`./guide-images/${imageName}`);
          }
        }
      }
    }
  }
  fs.writeFileSync(
    path.join(publicPackagesRoot, "index.json"),
    JSON.stringify({ files: packageFiles.sort(), assets: [...guideImageFiles].sort() }, null, 2) + "\n",
  );
}

// Reuse the bundled, offline-safe guide imagery from the Flutter app.
const mobileGuideImages = path.resolve(appRoot, "../mobile/assets/images");
const publicGuideImages = path.join(publicRoot, "guide-images");
if (fs.existsSync(mobileGuideImages)) {
  fs.cpSync(mobileGuideImages, publicGuideImages, { recursive: true, force: true });
}
