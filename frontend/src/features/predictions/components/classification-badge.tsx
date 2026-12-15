import { SignalBars } from "@/features/predictions/components/signal-bars";
import { CLASSIFICATION_BADGES } from "@/features/predictions/predictions.constants";
import type { Classification } from "@/features/predictions/predictions.types";
import { cn } from "@/utils/cn";

interface ClassificationBadgeProps {
  classification: Classification;
  size?: "sm" | "md";
  className?: string;
}

/** Risk label for a pick; meaning is carried by the text, the bars and colour only reinforce it. */
export function ClassificationBadge({
  classification,
  size = "sm",
  className,
}: ClassificationBadgeProps) {
  const { label, bars, className: tone } = CLASSIFICATION_BADGES[classification];
  return (
    <span
      data-classification={classification}
      className={cn(
        "inline-flex shrink-0 items-center gap-1.5 rounded-full font-semibold whitespace-nowrap",
        size === "sm" ? "py-1 pr-2.5 pl-2 text-xs" : "py-1.5 pr-3 pl-2.5 text-sm",
        tone,
        className,
      )}
    >
      <SignalBars lit={bars} className={size === "sm" ? "h-3 w-3.5" : "h-3.5 w-4"} />
      {label}
    </span>
  );
}
