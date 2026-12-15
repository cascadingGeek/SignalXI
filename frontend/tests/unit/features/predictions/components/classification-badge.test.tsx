import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ClassificationBadge } from "@/features/predictions/components/classification-badge";

describe("ClassificationBadge", () => {
  it.each([
    ["STRONG", "Strong Candidate", "3"],
    ["MODERATE", "Moderate Candidate", "2"],
    ["HIGH_RISK_AVOID", "High Risk (Avoid)", "1"],
    ["INSUFFICIENT_DATA", "Insufficient Data", "0"],
  ] as const)(
    "labels %s as %s in text, with %s decorative signal bars lit",
    (classification, label, lit) => {
      const { container } = render(<ClassificationBadge classification={classification} />);

      expect(screen.getByText(label)).toBeInTheDocument();
      const svg = container.querySelector("svg");
      expect(svg).toHaveAttribute("aria-hidden", "true");
      expect(svg).toHaveAttribute("data-lit", lit);
    },
  );

  it("draws dashed outlines only when no bar is lit (AC-5)", () => {
    const { container: none } = render(<ClassificationBadge classification="INSUFFICIENT_DATA" />);
    const { container: one } = render(<ClassificationBadge classification="HIGH_RISK_AVOID" />);

    expect(none.querySelectorAll("rect[stroke-dasharray]")).toHaveLength(3);
    expect(one.querySelectorAll("rect[stroke-dasharray]")).toHaveLength(0);
  });

  it("dims the unlit bars of a Moderate badge", () => {
    const { container } = render(<ClassificationBadge classification="MODERATE" />);

    const dimmed = [...container.querySelectorAll("rect")].map((r) =>
      r.classList.contains("opacity-25"),
    );
    expect(dimmed).toEqual([false, false, true]);
  });
});
