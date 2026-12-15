import type { ERROR_KINDS } from "@/constants/errors";

export type ErrorKind = (typeof ERROR_KINDS)[number];
export type DisplayErrorKind = ErrorKind | "offline";

export interface ErrorCopy {
  title: string;
  body: string;
  action: { label: string; type: "callback" } | { label: string; type: "link"; href: string };
}
