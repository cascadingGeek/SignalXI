import { render } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { BrandMark } from "@/components/brand/brand-mark";

describe("BrandMark", () => {
  it("is decorative, so the link around it supplies the name (AC-6)", () => {
    const { container } = render(<BrandMark />);

    expect(container.querySelector("svg")).toHaveAttribute("aria-hidden", "true");
  });

  it("draws three rising bars and the ball, coloured by theme tokens", () => {
    const { container } = render(<BrandMark />);

    expect(container.querySelectorAll("polygon")).toHaveLength(3);
    expect(container.querySelector("g")).toHaveClass("fill-primary");
    expect(container.querySelector("circle")).toHaveClass("fill-foreground");
  });

  it("passes the caller's size through", () => {
    const { container } = render(<BrandMark className="size-8" />);

    expect(container.querySelector("svg")).toHaveClass("size-8");
  });
});
