/** PRD classification for a pick; replace with the generated API type once the slate endpoint exists. */
export type Classification = "STRONG" | "MODERATE" | "HIGH_RISK_AVOID" | "INSUFFICIENT_DATA";

export interface BadgeStyle {
  label: string;
  bars: 0 | 1 | 2 | 3;
  className: string;
}
