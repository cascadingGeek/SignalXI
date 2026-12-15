import { useSyncExternalStore } from "react";

const noopSubscribe = () => () => {};

/** True only after hydration, so client only values never mismatch the server render. */
export function useMounted(): boolean {
  return useSyncExternalStore(
    noopSubscribe,
    () => true,
    () => false,
  );
}
