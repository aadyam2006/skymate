# SkyMate Mobile

The Android app bundles every published guide package, its SQLite database, and its available photos. Selecting a country from the search dialog opens it offline; there is no first-use guide download.

## Refresh the bundled guide assets

When the shared guide packages change, run this from `apps/mobile`:

```powershell
node scripts/bundle-guides.js
flutter pub get
flutter build apk --release
```

The bundler updates `assets/packages/guides`, the mobile package index, and the asset entries in `pubspec.yaml` from `shared/packages`. The signed release APK is written to `build/app/outputs/flutter-apk/app-release.apk`.
