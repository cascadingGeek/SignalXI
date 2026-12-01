import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";

function Drawer({ side }: { side?: "bottom" | "responsive" | "right" }) {
  return (
    <Sheet>
      <SheetTrigger>Open drawer</SheetTrigger>
      <SheetContent side={side}>
        <SheetTitle>Arsenal vs Brentford</SheetTitle>
        <SheetDescription>Primary pick and safer picks.</SheetDescription>
        <button type="button">Inside action</button>
      </SheetContent>
    </Sheet>
  );
}

const open = () => fireEvent.click(screen.getByRole("button", { name: "Open drawer" }));

describe("Sheet", () => {
  it("opens a dialog named by its title and described by its description (AC-16)", () => {
    render(<Drawer side="responsive" />);
    open();

    const dialog = screen.getByRole("dialog", { name: "Arsenal vs Brentford" });
    expect(dialog).toHaveAccessibleDescription("Primary pick and safer picks.");
  });

  it.each(["bottom", "responsive"] as const)(
    "gives the %s side a decorative drag handle",
    (side) => {
      render(<Drawer side={side} />);
      open();

      const dialog = screen.getByRole("dialog");
      expect(dialog).toHaveAttribute("data-side", side);
      expect(dialog.querySelector("[data-slot=sheet-handle]")).toHaveAttribute(
        "aria-hidden",
        "true",
      );
    },
  );

  it("hides the handle from 1024px up on the responsive side only (AC-16)", () => {
    render(<Drawer side="responsive" />);
    open();

    expect(screen.getByRole("dialog").querySelector("[data-slot=sheet-handle]")).toHaveClass(
      "lg:hidden",
    );
  });

  it("draws no handle on a side panel", () => {
    render(<Drawer side="right" />);
    open();

    expect(screen.getByRole("dialog").querySelector("[data-slot=sheet-handle]")).toBeNull();
  });

  it("closes on Escape and returns focus to the trigger (AC-16)", async () => {
    render(<Drawer side="responsive" />);
    const trigger = screen.getByRole("button", { name: "Open drawer" });
    open();

    fireEvent.keyDown(screen.getByRole("dialog"), { key: "Escape" });

    expect(await screen.findByRole("button", { name: "Open drawer" })).toHaveFocus();
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(trigger).toHaveAttribute("aria-expanded", "false");
  });

  it("closes from its labelled Close button (AC-16)", () => {
    render(<Drawer side="bottom" />);
    open();

    fireEvent.click(screen.getByRole("button", { name: "Close" }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("moves focus into the dialog when it opens", () => {
    render(<Drawer side="responsive" />);
    open();

    expect(screen.getByRole("dialog")).toContainElement(document.activeElement as HTMLElement);
  });
});
