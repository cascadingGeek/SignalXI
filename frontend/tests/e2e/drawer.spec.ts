import AxeBuilder from "@axe-core/playwright";
import { expect, type Locator, test } from "@playwright/test";

const settledBox = async (dialog: Locator) => {
  await dialog.evaluate((el) => Promise.all(el.getAnimations().map((a) => a.finished)));
  return dialog.boundingBox();
};

test.describe("responsive drawer on /dev/ui", () => {
  test("is a bottom sheet with a handle on a phone (AC-16)", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/dev/ui");
    await page.getByRole("button", { name: "Open match drawer" }).first().click();

    const dialog = page.getByRole("dialog", { name: "Arsenal vs Brentford" });
    await expect(dialog).toBeVisible();
    const box = await settledBox(dialog);
    expect(Math.round(box?.width ?? 0)).toBe(390);
    expect(Math.round((box?.y ?? 0) + (box?.height ?? 0))).toBe(844);
    await expect(dialog.locator("[data-slot=sheet-handle]")).toBeVisible();
  });

  test("is a right side panel no wider than 448px on desktop (AC-16)", async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 900 });
    await page.goto("/dev/ui");
    await page.getByRole("button", { name: "Open match drawer" }).first().click();

    const dialog = page.getByRole("dialog", { name: "Arsenal vs Brentford" });
    await expect(dialog).toBeVisible();
    const box = await settledBox(dialog);
    expect(Math.round(box?.width ?? 0)).toBe(448);
    expect(Math.round((box?.x ?? 0) + (box?.width ?? 0))).toBe(1366);
    await expect(dialog.locator("[data-slot=sheet-handle]")).toBeHidden();
  });

  test("keeps focus inside, passes axe, and closes on Escape (AC-12, AC-16)", async ({ page }) => {
    await page.goto("/dev/ui");
    await page.getByRole("button", { name: "Open match drawer" }).first().click();
    const dialog = page.getByRole("dialog");
    await expect(dialog).toBeVisible();

    const axe = await new AxeBuilder({ page }).include("[role=dialog]").analyze();
    expect(axe.violations.map((v) => v.id)).toEqual([]);

    for (let i = 0; i < 8; i += 1) await page.keyboard.press("Tab");
    expect(await page.evaluate(() => !!document.activeElement?.closest("[role=dialog]"))).toBe(
      true,
    );

    await page.keyboard.press("Escape");
    await expect(dialog).toBeHidden();
  });

  test("the kickoff prompt is a bottom sheet with 44px actions (AC-6, AC-12)", async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 900 });
    await page.goto("/dev/ui");
    await page.getByRole("button", { name: "Open kickoff alert prompt" }).first().click();

    const dialog = page.getByRole("dialog", { name: "Get a nudge before kickoff?" });
    await expect(dialog).toBeVisible();
    const box = await settledBox(dialog);
    expect(Math.round((box?.y ?? 0) + (box?.height ?? 0))).toBe(900);
    for (const name of ["Turn on alerts", "Not now"]) {
      const b = await dialog.getByRole("button", { name }).boundingBox();
      expect(b?.height).toBeGreaterThanOrEqual(44);
    }
  });
});

test.describe("shell and loader on /dev/ui", () => {
  test("guests and members get the same five tabs, with the last one swapped (AC-6)", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/dev/ui");
    const tabs = page.getByRole("navigation", { name: "Primary" }).getByRole("link");

    await expect(tabs).toHaveText(["Slate", "Live", "Audit", "Ledger", "Account"]);
    await page.getByRole("button", { name: "Guest" }).click();
    await expect(tabs).toHaveText(["Slate", "Live", "Audit", "Ledger", "Sign in"]);
  });

  test("the logo loader stands still under reduced motion (AC-15)", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.goto("/dev/ui");
    const loader = page.getByRole("status").filter({ hasText: "Loading today's slate" }).first();

    await expect(loader.locator("circle")).toHaveCSS("animation-name", "none");
    await expect(loader.locator("polygon").first()).toHaveCSS("animation-name", "none");
  });

  test("the logo loader animates when motion is allowed (AC-15)", async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "no-preference" });
    await page.goto("/dev/ui");
    const loader = page.getByRole("status").filter({ hasText: "Loading today's slate" }).first();

    await expect(loader.locator("circle")).toHaveCSS("animation-name", "signal-ball");
    await expect(loader.locator("polygon").first()).toHaveCSS("animation-name", "signal-bar");
  });
});
