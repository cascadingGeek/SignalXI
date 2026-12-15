"use client";

import { QueryClientProvider } from "@tanstack/react-query";
import { ThemeProvider } from "next-themes";
import type { ReactNode } from "react";

import { ThemeColorSync } from "@/components/theme/theme-color-sync";
import { DEFAULT_THEME, THEME_STORAGE_KEY, THEMES } from "@/constants/theme";
import { getQueryClient } from "@/lib/query-client";

/** App wide client providers: theme, then server state. */
export function AppProviders({ children }: { children: ReactNode }) {
  return (
    <ThemeProvider
      attribute="class"
      defaultTheme={DEFAULT_THEME}
      enableSystem={false}
      themes={[...THEMES]}
      storageKey={THEME_STORAGE_KEY}
      disableTransitionOnChange
    >
      <ThemeColorSync />
      <QueryClientProvider client={getQueryClient()}>{children}</QueryClientProvider>
    </ThemeProvider>
  );
}
