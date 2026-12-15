import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

// Scans all of src so new folders are covered by default; only the token source and documented exceptions are skipped.
const SKIPPED = new Set([
  "src/styles",
  "src/components/ui",
  "src/types/api.gen.ts",
  "src/app/favicon.ico",
  "src/app/global-error.tsx",
  "src/app/layout.tsx",
]);
const BANNED =
  /#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b|\b(?:rgba?|hsla?|oklch)\(|-\[(?:#|rgb|hsl|oklch|color)/i;

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (SKIPPED.has(path)) return [];
    return statSync(path).isDirectory() ? files(path) : [path];
  });
}

describe("colour tokens only", () => {
  it("no source file outside the token source carries a colour literal", () => {
    const offenders = files("src").filter((f) => BANNED.test(readFileSync(f, "utf8")));
    expect(offenders).toEqual([]);
  });

  it("scans every top level folder in src", () => {
    const scanned = new Set(files("src").map((f) => f.split("/")[1]));
    for (const dir of [
      "app",
      "components",
      "constants",
      "data",
      "features",
      "hooks",
      "layouts",
      "lib",
      "providers",
      "types",
      "utils",
    ]) {
      expect(scanned).toContain(dir);
    }
  });
});
