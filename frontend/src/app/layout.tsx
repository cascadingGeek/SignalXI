import type { Metadata, Viewport } from "next";

import { SiteFooter } from "@/layouts/site-footer";
import { env } from "@/lib/env";
import { AppProviders } from "@/providers/app-providers";
import { fontVariables } from "@/styles/fonts";
import { cn } from "@/utils/cn";

import "@/styles/globals.css";

export const metadata: Metadata = {
  metadataBase: new URL(env.NEXT_PUBLIC_SITE_URL),
  title: { default: "SignalXI", template: "%s · SignalXI" },
  description: "Daily football predictions that filter risk, with every pick graded in public.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#070b12",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" suppressHydrationWarning className={cn("h-full antialiased", ...fontVariables)}>
      <body className="flex min-h-full flex-col bg-background font-sans text-foreground has-data-bottom-nav:pb-[calc(4.5rem+1px+env(safe-area-inset-bottom))] lg:has-data-bottom-nav:pb-0">
        <AppProviders>
          {children}
          <SiteFooter />
        </AppProviders>
      </body>
    </html>
  );
}
