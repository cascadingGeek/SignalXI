import { ChartColumn, CircleUser, LayoutList, LogIn, Radio, ReceiptText } from "lucide-react";

import { errorCopy } from "@/data/error-copy";
import type { Classification } from "@/features/predictions/predictions.types";
import type { AdSize } from "@/types/ads";
import type { DisplayErrorKind } from "@/types/errors";

export const CLASSIFICATIONS: Classification[] = [
  "STRONG",
  "MODERATE",
  "HIGH_RISK_AVOID",
  "INSUFFICIENT_DATA",
];
export const AD_SIZES: AdSize[] = [
  "320x50",
  "320x100",
  "300x250",
  "native",
  "728x90",
  "970x90",
  "300x600",
];
const SHARED_NAV = [
  { href: "#", label: "Slate", icon: LayoutList },
  { href: "#live", label: "Live", icon: Radio },
  { href: "#audit", label: "Audit", icon: ReceiptText },
  { href: "#ledger", label: "Ledger", icon: ChartColumn },
];
export const NAV_SETS = {
  member: [...SHARED_NAV, { href: "#account", label: "Account", icon: CircleUser }],
  guest: [...SHARED_NAV, { href: "#sign-in", label: "Sign in", icon: LogIn }],
};
export const HEADER_NAV = [
  { href: "#", label: "Slate" },
  { href: "#live", label: "Live" },
  { href: "#audit", label: "Slip audit" },
  { href: "#ledger", label: "Ledger" },
  { href: "#pricing", label: "Pricing" },
];
export const MATCH_PICKS = [
  { section: "Main", market: "Draw No Bet · Arsenal", classification: "STRONG" },
  { section: "Goals", market: "Over 1.5 Goals", classification: "STRONG" },
  { section: "Half", market: "1st Half Over 0.5 Goals", classification: "MODERATE" },
] as const;
export const DISPLAY_ERROR_KINDS = Object.keys(errorCopy) as DisplayErrorKind[];
