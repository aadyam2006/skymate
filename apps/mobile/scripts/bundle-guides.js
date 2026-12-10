const fs = require('fs');
const path = require('path');

const appRoot = path.resolve(__dirname, '..');
const repoRoot = path.resolve(appRoot, '../..');
const sharedRoot = path.join(repoRoot, 'shared', 'packages');
const assetRoot = path.join(appRoot, 'assets', 'packages');
const guidesRoot = path.join(assetRoot, 'guides');
const indexPath = path.join(sharedRoot, 'index.json');
const pubspecPath = path.join(appRoot, 'pubspec.yaml');

const index = JSON.parse(fs.readFileSync(indexPath, 'utf8'));
fs.rmSync(guidesRoot, { recursive: true, force: true });
fs.mkdirSync(guidesRoot, { recursive: true });

let imageCount = 0;
const packageFoldersWithImages = new Set();
for (const entry of index.packages || []) {
  const sourceDir = path.join(sharedRoot, entry.folder);
  const sourceManifest = path.join(sourceDir, entry.manifest_file);
  const packageDir = path.join(guidesRoot, entry.folder);
  if (!/^[a-z0-9_-]+$/.test(entry.folder)) {
    throw new Error(`Unsafe package folder: ${entry.folder}`);
  }
  const manifest = JSON.parse(fs.readFileSync(sourceManifest, 'utf8'));
  fs.mkdirSync(packageDir, { recursive: true });

  for (const section of ['landmarks', 'foods']) {
    for (const item of manifest[section] || []) {
      const originalAsset = item.image_asset;
      if (!originalAsset) continue;

      let source;
      let assetRelativePath;
      if (originalAsset.replaceAll('\\', '/').startsWith('assets/images/')) {
        source = path.join(appRoot, originalAsset.replaceAll('/', path.sep));
        if (!fs.existsSync(source)) {
          throw new Error(`${entry.destination_id}: missing photo ${originalAsset}`);
        }
        // Legacy city photos already live in the shared Flutter image folder.
        // Keep one copy instead of duplicating each photo in its guide folder.
        imageCount += 1;
        continue;
      } else {
        assetRelativePath = originalAsset.replaceAll('\\', '/');
        source = path.join(sourceDir, assetRelativePath);
      }
      if (!fs.existsSync(source)) {
        throw new Error(`${entry.destination_id}: missing photo ${originalAsset}`);
      }
      const destination = path.join(packageDir, assetRelativePath.replaceAll('/', path.sep));
      fs.mkdirSync(path.dirname(destination), { recursive: true });
      fs.copyFileSync(source, destination);
      packageFoldersWithImages.add(entry.folder);
      item.image_asset = path.posix.join(
        'assets/packages/guides',
        entry.folder,
        assetRelativePath,
      );
      imageCount += 1;
    }
  }

  const database = entry.database_file || manifest.manifest?.checksum_file;
  if (!database) throw new Error(`${entry.destination_id}: no SQLite database listed`);
  fs.copyFileSync(path.join(sourceDir, database), path.join(packageDir, database));
  fs.writeFileSync(
    path.join(packageDir, entry.manifest_file),
    `${JSON.stringify(manifest, null, 2)}\n`,
    'utf8',
  );
}

fs.copyFileSync(indexPath, path.join(assetRoot, 'index.json'));
const guideAssetLines = [];
for (const entry of index.packages || []) {
  const guidePath = `assets/packages/guides/${entry.folder}/`;
  guideAssetLines.push(`    - ${guidePath}`);
  if (packageFoldersWithImages.has(entry.folder)) {
    guideAssetLines.push(`    - ${guidePath}images/`);
  }
}
const pubspec = fs.readFileSync(pubspecPath, 'utf8');
const assetsBlock = [
  '  assets:',
  '    - assets/packages/index.json',
  '    - assets/images/',
  '    - assets/destination_catalog.json',
  ...guideAssetLines,
  '',
].join('\n');
const updatedPubspec = pubspec.replace(/  assets:\r?\n(?:    - .*\r?\n)*/m, assetsBlock);
if (!/  assets:\r?\n(?:    - .*\r?\n)*/m.test(pubspec)) {
  throw new Error('Could not find the pubspec assets block.');
}
fs.writeFileSync(pubspecPath, updatedPubspec, 'utf8');
console.log(`Bundled ${index.packages.length} guide packages and ${imageCount} photos.`);
