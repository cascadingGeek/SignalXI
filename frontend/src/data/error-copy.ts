import type { DisplayErrorKind, ErrorCopy } from "@/types/errors";

/** User facing copy for every API error kind plus `offline`. */
export const errorCopy: Record<DisplayErrorKind, ErrorCopy> = {
  offline: {
    title: "You're offline",
    body: "Check your data or WiFi. We'll show the last saved slate where we can.",
    action: { label: "Retry", type: "callback" },
  },
  internal: {
    title: "Something went wrong",
    body: "This is on our side, not yours. Try again in a moment.",
    action: { label: "Try again", type: "callback" },
  },
  unavailable: {
    title: "We're having trouble right now",
    body: "A service we rely on isn't responding. This is on our side, not yours.",
    action: { label: "Try again", type: "callback" },
  },
  rate_limited: {
    title: "Slow down a little",
    body: "Too many requests in a short time. Wait about 30 seconds, then try again.",
    action: { label: "Try again", type: "callback" },
  },
  unauthorized: {
    title: "You've been signed out",
    body: "Your session ended. Sign in again to carry on.",
    action: { label: "Sign in", type: "link", href: "/" },
  },
  forbidden: {
    title: "This isn't available on your plan",
    body: "Upgrade to see it, or go back to today's free picks.",
    action: { label: "See plans", type: "link", href: "/" },
  },
  not_found: {
    title: "We couldn't find that",
    body: "It may have moved or expired.",
    action: { label: "Go to today's slate", type: "link", href: "/" },
  },
  invalid: {
    title: "Something in that request wasn't right",
    body: "Check what you entered and try again.",
    action: { label: "Try again", type: "callback" },
  },
  conflict: {
    title: "That changed while you were looking",
    body: "Refresh to see the latest.",
    action: { label: "Refresh", type: "callback" },
  },
};
