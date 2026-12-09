# 🚀 SkyMate Multi-Platform Distribution Guide
### Publishing to Website (PWA), Google Play Store (Android), and Apple App Store (iOS)

> **Project status:** This is a planned distribution guide, not proof that store packages are ready. The current `apps/mobile` directory contains Flutter source and bundled guides, but does not yet contain generated Android or iOS platform projects or signed release builds. The web app also uses external photo, icon, and font assets; verify those assets and offline behavior before promising a fully offline experience. Complete device testing and release configuration before following the store steps below.

SkyMate currently includes a web PWA and Flutter mobile source:
1. **Web PWA (`apps/web`)**: Bundles destination content and local tools, with a service worker for the app shell. Photos, icons, fonts, system speech voices, and server sync may still depend on the device or network.
2. **Flutter source (`apps/mobile`)**: Includes bundled destination guides and mobile UI. Native Android and iOS projects, signed builds, and device validation are still required before store submission.

---

## 1. 🌐 Publishing to the Web (Production PWA)

Deploying SkyMate online allows users worldwide to access the app, and immediately activates browser installation prompts on Android, Windows, Mac, and iOS.

### Option A: Vercel (Recommended — 60 Seconds)
1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```
2. Navigate to `apps/web`:
   ```bash
   cd apps/web
   vercel deploy --prod
   ```
3. Your app is instantly live with SSL and edge caching at `https://skymate.vercel.app`!

### Option B: Netlify (Drag & Drop)
1. Open [app.netlify.com/drop](https://app.netlify.com/drop).
2. Drag and drop the `apps/web` folder directly into the browser window.
3. Your PWA is live in seconds.

### Option C: Docker Self-Hosting (Flask Backend + Web Cockpit)
```bash
docker build -t skymate-travel .
docker run -d -p 8000:8000 --name skymate skymate-travel
```

---

## 2. 📱 Publishing to Google Play Store (Android)

Google officially endorses **Trusted Web Activities (TWA)** to publish Progressive Web Apps directly to Google Play. Apps like Twitter Lite, Trivago, and Pinterest use this exact mechanism.

### Method 1: PWABuilder (Fastest & Easiest — No Android Studio Needed)
1. Deploy `apps/web` to your production URL (e.g. `https://skymate.vercel.app`).
2. Visit **[PWABuilder.com](https://www.pwabuilder.com)**.
3. Paste your URL and click **Start**.
4. Click **Package For Stores** → **Android (Google Play)**.
5. Enter:
   - **Package ID:** `app.skymate.travel`
   - **App Name:** `SkyMate — Offline AI Travel Companion`
6. Click **Generate Package**. PWABuilder generates a signed `.aab` (Android App Bundle).
7. Log into your [Google Play Console](https://play.google.com/console), create a new app, and upload the `.aab` file!

### Method 2: Google Bubblewrap CLI (Advanced Developers)
1. Run:
   ```bash
   npm install -g @bubblewrap/cli
   bubblewrap build
   ```
2. Bubblewrap reads `twa-manifest.json` and outputs `app-release-bundle.aab`.

### Digital Asset Links Verification:
Google Play requires domain ownership verification. We have pre-configured `apps/web/.well-known/assetlinks.json`. Once your production site is live, Google verifies that your Play Store app and your website are linked.

---

## 3. 🍎 Publishing to Apple App Store (iOS)

Apple allows web-based applications packaged via **Capacitor** (by Ionic) or native Flutter to be submitted directly to App Store Connect.

### Method 1: Capacitor iOS Container
1. Initialize Capacitor:
   ```bash
   npm install @capacitor/core @capacitor/cli @capacitor/ios
   npx cap add ios
   ```
2. Copy web assets:
   ```bash
   npx cap copy
   ```
3. Open in Xcode:
   ```bash
   npx cap open ios
   ```
4. In Xcode:
   - Select your Apple Developer Team under **Signing & Capabilities**.
   - Set Bundle Identifier to `app.skymate.travel`.
   - Select **Product → Archive**.
   - Click **Distribute App** to upload directly to TestFlight and Apple App Store Connect!

### Method 2: Instant iOS Home Screen Install (Zero App Store Review Wait)
Any iPhone or iPad user visiting your website can immediately install SkyMate with zero download size:
1. Open the website in **Safari**.
2. Tap the **Share** button (`⎋`).
3. Tap **"Add to Home Screen"** (`⊞`).
4. The custom SkyMate icon and launch screen will appear on the iOS home screen, running in standalone full-screen offline mode with zero address bar!

---

## 4. 🧰 Summary of Newly Added Offline Features

| Feature | Status | Offline Capability |
| :--- | :--- | :--- |
| **Voice Pronunciation (TTS)** | Implemented; device-dependent | Uses the browser/device speech API. Available voices and offline support depend on the user's operating system. |
| **Currency & Budget Hub** | Implemented; rates are references | Math runs locally. Reference exchange rates are not live financial rates. |
| **Vector Maps** | Implemented | Inline SVG maps do not require external map tiles. |
| **PWA Service Worker & Manifest** | Implemented; verify offline on each browser | Caches the app shell and runtime assets; external media may not be available until fetched and cached. |
| **Store Configuration** | Not release-ready | Starter files exist, but production domain verification, native project setup, signing, and store checks remain. |
