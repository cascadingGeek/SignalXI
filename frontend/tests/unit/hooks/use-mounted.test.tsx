import { render, screen } from "@testing-library/react";
import { renderToString } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { useMounted } from "@/hooks/use-mounted";

function Probe() {
  return <span>{useMounted() ? "mounted" : "server"}</span>;
}

describe("useMounted", () => {
  it("is false during the server render", () => {
    expect(renderToString(<Probe />)).toContain("server");
  });

  it("is true once rendered in the browser", () => {
    render(<Probe />);

    expect(screen.getByText("mounted")).toBeInTheDocument();
  });
});
