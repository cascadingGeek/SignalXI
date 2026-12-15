import { ERROR_KINDS } from "@/constants/errors";
import { ApiError } from "@/lib/api-error";
import type { DisplayErrorKind, ErrorKind } from "@/types/errors";

export function isErrorKind(kind: string): kind is ErrorKind {
  return (ERROR_KINDS as readonly string[]).includes(kind);
}

/** Maps any thrown value to the kind whose copy the user should see. */
export function toErrorKind(error: unknown): DisplayErrorKind {
  if (error instanceof TypeError && typeof navigator !== "undefined" && !navigator.onLine) {
    return "offline";
  }
  if (error instanceof ApiError && isErrorKind(error.kind)) return error.kind;
  return "internal";
}
