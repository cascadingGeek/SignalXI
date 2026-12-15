import { cn } from "@/utils/cn";

const BARS = [
  { x: 0, y: 9, h: 5 },
  { x: 6, y: 5, h: 9 },
  { x: 12, y: 1, h: 13 },
] as const;

/** Three rising signal bars; `lit` of them are filled, none lit draws dashed outlines. */
export function SignalBars({ lit, className }: { lit: 0 | 1 | 2 | 3; className?: string }) {
  return (
    <svg
      viewBox="0 0 16 14"
      aria-hidden
      data-lit={lit}
      className={cn("shrink-0 fill-current", className)}
    >
      {BARS.map((b, i) =>
        lit === 0 ? (
          <rect
            key={b.x}
            x={b.x + 0.5}
            y={b.y + 0.5}
            width={3}
            height={b.h - 1}
            rx={1}
            className="fill-none stroke-current"
            strokeDasharray="1.5 1.5"
          />
        ) : (
          <rect
            key={b.x}
            x={b.x}
            y={b.y}
            width={4}
            height={b.h}
            rx={1}
            className={i < lit ? undefined : "opacity-25"}
          />
        ),
      )}
    </svg>
  );
}
