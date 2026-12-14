import { useMemo } from "react";

export function useTotal(items: number[]): number {
  return useMemo(() => items.reduce((a, b) => a + b, 0), [items]);
}
