import { useEffect, useId, useRef, useState, type ReactNode } from "react";
import { addDays, isoDay } from "./clock";

// A date textbox that opens a one-month calendar. Each day is a <button> whose accessible name is
// the full date ("2026-07-21"), so "click 2026-07-21" finds exactly one control: never render two
// months at once or days of the neighbouring months as buttons, which would give two "2026-07-21".
// Days outside [min, max] are disabled (still visible). Typing in the textbox stays possible.

const ISO = /^\d{4}-\d{2}-\d{2}$/;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
  "November", "December"];

export type DateFieldProps = {
  label: string;
  /** The field's text, normally "YYYY-MM-DD". */
  value: string;
  /** Called with the chosen day, or with the typed text. */
  onChange: (value: string) => void;
  /** First and last selectable days, "YYYY-MM-DD" (inclusive). */
  min?: string;
  max?: string;
  /** Extra content shown under a day number, for example its fare ("¥460"). */
  dayInfo?: (day: string) => ReactNode;
  /** Open the calendar when the field appears (for example after "Add return"). */
  defaultOpen?: boolean;
  placeholder?: string;
  error?: string;
  className?: string;
};

function monthOf(day: string) {
  return day.slice(0, 7); // "YYYY-MM"
}

function shiftMonth(month: string, delta: number) {
  const [year, index] = month.split("-").map(Number);
  const date = new Date(Date.UTC(year, index - 1 + delta, 1));
  return date.toISOString().slice(0, 7);
}

export function DateField({ label, value, onChange, min, max, dayInfo, defaultOpen = false, placeholder, error,
    className }: DateFieldProps) {
  const id = useId();
  const [open, setOpen] = useState(defaultOpen);
  const [month, setMonth] = useState(() => monthOf(ISO.test(value) ? value : min && ISO.test(min) ? min : isoDay()));
  const box = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (ISO.test(value)) setMonth(monthOf(value));
  }, [value]);

  useEffect(() => {
    if (!open) return;
    const outside = (event: MouseEvent) => {
      if (box.current && !box.current.contains(event.target as Node)) setOpen(false);
    };
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("mousedown", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [open]);

  const [year, monthIndex] = month.split("-").map(Number);
  const first = `${month}-01`;
  const length = new Date(Date.UTC(year, monthIndex, 0)).getUTCDate();
  const leading = new Date(`${first}T00:00:00Z`).getUTCDay(); // 0 = Sunday
  const days = Array.from({ length }, (_, offset) => addDays(first, offset));
  const selectable = (day: string) => (!min || day >= min) && (!max || day <= max);

  return (
    <div ref={box} className={className ?? "relative"}>
      <label htmlFor={id} className="block font-medium">{label}</label>
      <input id={id} type="text" value={value} placeholder={placeholder ?? label} autoComplete="off"
        aria-invalid={error ? true : undefined} aria-describedby={error ? `${id}-error` : undefined}
        className="block w-full rounded border border-gray-300 px-3 py-2"
        // Opens on click only: typing (or a test's fill) closes it, so the calendar never covers the
        // button the user presses next (a real test filled the date, then clicked Search under it).
        onClick={() => setOpen(true)} onChange={event => { setOpen(false); onChange(event.target.value); }} />
      {error ? <p id={`${id}-error`} className="text-sm text-red-600">{error}</p> : null}
      {open ? (
        <div className="absolute z-20 mt-1 w-80 rounded border border-gray-300 bg-white p-3 shadow-lg">
          <div className="mb-2 flex items-center justify-between">
            <button type="button" className="px-2" onClick={() => setMonth(shiftMonth(month, -1))}>Previous month</button>
            <span className="font-medium">{MONTHS[monthIndex - 1]} {year}</span>
            <button type="button" className="px-2" onClick={() => setMonth(shiftMonth(month, 1))}>Next month</button>
          </div>
          <div className="grid grid-cols-7 gap-1 text-center text-sm">
            {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map(name => <span key={name} className="text-gray-500">{name}</span>)}
            {Array.from({ length: leading }, (_, index) => <span key={`blank-${index}`} />)}
            {days.map(day => (
              <button key={day} type="button" aria-label={day} disabled={!selectable(day)}
                aria-pressed={day === value ? true : undefined}
                className={`rounded p-1 ${day === value ? "bg-blue-600 text-white" : "hover:bg-blue-50"} disabled:text-gray-300`}
                onClick={() => { onChange(day); setOpen(false); }}>
                <span className="block">{Number(day.slice(8))}</span>
                {dayInfo ? <span className="block text-xs">{dayInfo(day)}</span> : null}
              </button>
            ))}
          </div>
        </div>
      ) : null}
    </div>
  );
}
