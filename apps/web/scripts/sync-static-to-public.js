const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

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
const packageRecords = [];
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
      const manifest = pack.manifest || {};
      const sqliteName = manifest.checksum_file;
      const sqliteSource = sqliteName ? path.join(cityRoot, sqliteName) : "";
      const sqliteTarget = sqliteName ? path.join(publicPackagesRoot, "databases", sqliteName) : "";
      if (sqliteName && fs.existsSync(sqliteSource)) {
        fs.mkdirSync(path.dirname(sqliteTarget), { recursive: true });
        fs.copyFileSync(sqliteSource, sqliteTarget);
      }
      const imageAssets = [];
      for (const section of ["landmarks", "foods"]) {
        for (const item of pack[section] || []) {
          const imageAsset = item.image_asset;
          if (imageAsset) {
            const imageName = path.basename(imageAsset.replaceAll("\\", "/"));
            const isLegacyBundledImage = String(imageAsset).replaceAll("\\", "/").startsWith("assets/images/");
            const publicImageName = isLegacyBundledImage ? imageName : `${manifest.destination_id}_${imageName}`;
            guideImageFiles.add(`./guide-images/${publicImageName}`);
            let sourcePath = path.join(cityRoot, imageAsset);
            let repositoryPath = path.posix.join("shared/packages", city.name, imageAsset.replaceAll("\\", "/"));
            if (!fs.existsSync(sourcePath)) {
              sourcePath = path.join(path.resolve(appRoot, "../mobile"), imageAsset);
              repositoryPath = path.posix.join("apps/mobile", imageAsset.replaceAll("\\", "/"));
            }
            if (fs.existsSync(sourcePath)) {
              const imageBytes = fs.readFileSync(sourcePath);
              imageAssets.push({
                asset_path: imageAsset,
                repository_path: repositoryPath,
                size_bytes: imageBytes.length,
                checksum_sha256: crypto.createHash("sha256").update(imageBytes).digest("hex")
              });
            }
          }
        }
      }
      packageRecords.push({
        destination_id: manifest.destination_id,
        package_id: manifest.package_id,
        name: manifest.name,
        country: manifest.country,
        region: manifest.region || manifest.administrative_area || null,
        coverage_scope: manifest.coverage_scope || null,
        version: manifest.version,
        folder: city.name,
        manifest_file: file,
        database_file: sqliteName || null,
        checksum_sha256: manifest.checksum_sha256,
        size_bytes: manifest.size_bytes,
        image_assets: [...new Map(imageAssets.map(asset => [asset.asset_path, asset])).values()]
      });
    }
  }
  fs.writeFileSync(
    path.join(sharedPackagesRoot, "index.json"),
    JSON.stringify({ schema_version: "1.0.0", packages: packageRecords.sort((a, b) => a.destination_id.localeCompare(b.destination_id)) }, null, 2) + "\n",
  );
  fs.copyFileSync(path.join(sharedPackagesRoot, "index.json"), path.join(appRoot, "../mobile/assets/packages/index.json"));
  fs.writeFileSync(
    path.join(publicPackagesRoot, "index.json"),
    JSON.stringify({ files: packageFiles.sort(), assets: [...guideImageFiles].sort(), packages: packageRecords }, null, 2) + "\n",
  );
}

// Reuse the bundled, offline-safe guide imagery from the Flutter app.
const mobileGuideImages = path.resolve(appRoot, "../mobile/assets/images");
const publicGuideImages = path.join(publicRoot, "guide-images");
if (fs.existsSync(mobileGuideImages)) {
  fs.cpSync(mobileGuideImages, publicGuideImages, { recursive: true, force: true });
}
for (const record of packageRecords) {
  for (const asset of record.image_assets || []) {
    if (!asset.repository_path.startsWith("shared/packages/")) continue;
    const source = path.resolve(appRoot, "../..", asset.repository_path);
    if (!fs.existsSync(source)) continue;
    fs.mkdirSync(publicGuideImages, { recursive: true });
    fs.copyFileSync(source, path.join(publicGuideImages, `${record.destination_id}_${path.basename(source)}`));
  }
}
