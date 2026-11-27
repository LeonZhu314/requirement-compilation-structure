import { CLOCK } from "./clock-config.js";

// The application's clock. When the requirements fix the instant the application starts at, "now"
// is that instant plus the time elapsed since the server started (or that instant, if fixed).
const bootedAt = Date.now();
const start = CLOCK ? Date.parse(CLOCK.start) : Number.NaN;

/** The current instant in milliseconds. Use it instead of Date.now() / new Date() for every "now":
 *  today, default dates, date limits, created/updated times, expiries and countdown deadlines. */
export function now(): number {
  if (!CLOCK) return Date.now();
  return CLOCK.advances ? start + (Date.now() - bootedAt) : start;
}

/** now() as a Date, and as an ISO string to store in the database (never CURRENT_TIMESTAMP). */
export const nowDate = (): Date => new Date(now());
export const nowIso = (): string => nowDate().toISOString();

/** The time zone the requirements use for dates. */
export const timeZone: string = CLOCK?.timeZone ?? "UTC";

/** "YYYY-MM-DD" of an instant (default: now) in the requirements' time zone. */
export function isoDay(ms: number = now()): string {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone, year: "numeric", month: "2-digit", day: "2-digit" })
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

/** What GET /api/clock answers; the browser's clock (frontend/src/lib/clock.ts) follows it. */
export const clockState = () => ({ now: now(), timeZone, advances: CLOCK ? CLOCK.advances : true });
