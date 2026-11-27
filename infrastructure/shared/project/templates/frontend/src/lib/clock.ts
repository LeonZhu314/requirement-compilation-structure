import { useEffect, useState } from "react";

// The browser follows the server's clock (backend/src/lib/clock.ts): the requirements may fix the
// instant the application starts at, so the machine date is never "today". Only the time elapsed
// in the browser is added, which also follows a test that controls the browser clock.
let offset = 0;
let zone = "UTC";

/** Called once before the first render (main.tsx). */
export async function syncClock(): Promise<void> {
  try {
    const response = await fetch("/api/clock", { credentials: "same-origin" });
    if (!response.ok) return;
    const state = (await response.json()) as { now: number; timeZone: string };
    offset = state.now - Date.now();
    zone = state.timeZone;
  } catch {
    // No server clock: the machine clock is used.
  }
}

/** The current instant in milliseconds. Use it instead of Date.now() / new Date() everywhere. */
export const now = (): number => Date.now() + offset;
export const nowDate = (): Date => new Date(now());

/** The time zone the requirements use for dates. */
export const timeZone = (): string => zone;

/** "YYYY-MM-DD" of an instant (default: now) in the requirements' time zone. */
export function isoDay(ms: number = now()): string {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit" })
    .formatToParts(new Date(ms));
  const part = (type: string) => parts.find(p => p.type === type)?.value ?? "";
  return `${part("year")}-${part("month")}-${part("day")}`;
}

/** The "YYYY-MM-DD" day `days` after `day` (negative: before). */
export function addDays(day: string, days: number): string {
  const date = new Date(`${day}T00:00:00Z`);
  date.setUTCDate(date.getUTCDate() + days);
  return date.toISOString().slice(0, 10);
}

/** Format an instant in the requirements' time zone. */
export const formatInstant = (ms: number, options: Intl.DateTimeFormatOptions = {}, locale = "en-US"): string =>
  new Intl.DateTimeFormat(locale, { timeZone: zone, ...options }).format(new Date(ms));

/** The current instant, refreshed every `intervalMs` (countdowns, "time remaining"). */
export function useNow(intervalMs = 1000): number {
  const [value, setValue] = useState(now);
  useEffect(() => {
    const timer = setInterval(() => setValue(now()), intervalMs);
    return () => clearInterval(timer);
  }, [intervalMs]);
  return value;
}
