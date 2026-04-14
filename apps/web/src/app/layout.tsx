import type { Metadata } from "next";
import { Inter, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";
import { Providers } from "./providers";
import { TopNav } from "@/components/TopNav";
import { PageContainer } from "@/components/PageContainer";

const plusJakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700", "800"],
  variable: "--font-headline",
});

const inter = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-body",
});

export const metadata: Metadata = {
  title: "Spoffline — Spotify downloader",
  description:
    "Paste a Spotify album, playlist, or track link to fetch tracks and download audio via spotDL.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${plusJakarta.variable} ${inter.variable}`}>
      <body className="font-sans antialiased selection:bg-primary selection:text-on-primary">
        <Providers>
          <div className="min-h-screen bg-surface text-on-surface">
            <TopNav
              items={[
                { key: "analyze", label: "Analyze", href: "/" },
                { key: "download", label: "Download", href: "/download" },
                { key: "history", label: "History", href: "/history" },
                { key: "done", label: "Done", href: "/done" },
              ]}
            />
            <PageContainer className="pt-10">{children}</PageContainer>
          </div>
        </Providers>
      </body>
    </html>
  );
}
