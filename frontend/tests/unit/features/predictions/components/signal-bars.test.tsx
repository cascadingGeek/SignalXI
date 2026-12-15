import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { SignalBars } from "@/features/predictions/components/signal-bars";

function bars(lit: 0 | 1 | 2 | 3) {
  const { container } = render(<SignalBars lit={lit} />);
  return { svg: container.querySelector("svg"), rects: [...container.querySelectorAll("rect")] };
}

describe("SignalBars", () => {
  it("is decorative and always draws three bars", () => {
    const { svg, rects } = bars(2);

    expect(svg).toHaveAttribute("aria-hidden");
    expect(svg).toHaveAttribute("data-lit", "2");
    expect(rects).toHaveLength(3);
  });

  it("dims only the bars above the lit count", () => {
    const { rects } = bars(1);

    expect(rects.map((r) => r.classList.contains("opacity-25"))).toEqual([false, true, true]);
  });

  it("draws dashed outlines when none are lit", () => {
    const { rects } = bars(0);

    expect(rects.every((r) => r.getAttribute("stroke-dasharray") === "1.5 1.5")).toBe(true);
  });
});
