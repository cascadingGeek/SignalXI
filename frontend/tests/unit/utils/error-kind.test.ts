import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/lib/api-error";
import { isErrorKind, toErrorKind } from "@/utils/error-kind";

describe("toErrorKind", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("maps a known ApiError kind and falls back to internal for anything else", () => {
    expect(toErrorKind(new ApiError(429, "rate_limited", "slow"))).toBe("rate_limited");
    expect(toErrorKind(new ApiError(418, "teapot", "?"))).toBe("internal");
    expect(toErrorKind("boom")).toBe("internal");
    expect(isErrorKind("teapot")).toBe(false);
  });

  it("reports offline for a failed fetch while the browser is offline", () => {
    vi.stubGlobal("navigator", { onLine: false });
    expect(toErrorKind(new TypeError("Failed to fetch"))).toBe("offline");
  });

  it("does not report offline for a TypeError while online", () => {
    vi.stubGlobal("navigator", { onLine: true });
    expect(toErrorKind(new TypeError("Failed to fetch"))).toBe("internal");
  });
});
