import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SkyMate — Offline AI Travel Companion",
  description: "Explore, learn, and plan your journey without internet connectivity.",
  icons: { icon: "/icons/icon-192.png", apple: "/icons/apple-touch-icon.png" },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-slate-950 text-slate-100 antialiased min-h-screen">
        {children}
      </body>
    </html>
  );
}

