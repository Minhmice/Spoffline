"use client";

import { DownloadStoreProvider } from "@/lib/download-store";

export function Providers({ children }: { children: React.ReactNode }) {
  return <DownloadStoreProvider>{children}</DownloadStoreProvider>;
}
