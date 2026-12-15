import { describe, expect, it } from "vitest";

import { ERROR_KINDS } from "@/constants/errors";
import { errorCopy } from "@/data/error-copy";

describe("error copy", () => {
  it("has copy with one action for every backend kind plus offline", () => {
    for (const kind of [...ERROR_KINDS, "offline" as const]) {
      expect(errorCopy[kind].title).not.toBe("");
      expect(errorCopy[kind].action.label).not.toBe("");
    }
  });
});
