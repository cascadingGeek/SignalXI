import type { BadgeStyle, Classification } from "@/features/predictions/predictions.types";

export const CLASSIFICATION_BADGES: Record<Classification, BadgeStyle> = {
  STRONG: { label: "Strong Candidate", bars: 3, className: "bg-strong-bg text-strong" },
  MODERATE: { label: "Moderate Candidate", bars: 2, className: "bg-moderate-bg text-moderate" },
  HIGH_RISK_AVOID: { label: "High Risk (Avoid)", bars: 1, className: "bg-avoid-bg text-avoid" },
  INSUFFICIENT_DATA: {
    label: "Insufficient Data",
    bars: 0,
    className: "bg-insufficient-bg text-insufficient",
  },
};
