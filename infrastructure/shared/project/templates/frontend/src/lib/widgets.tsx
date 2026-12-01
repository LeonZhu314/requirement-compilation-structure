import { useEffect, useId, useMemo, useRef, useState, type ReactNode } from "react";
import { useNow } from "./clock";

// Interactive pieces whose accessible structure tests rely on: the role, the name and the state
// attributes are fixed here once, so a page only passes the texts the requirement gives.


/** Tabs: role="tablist" named by `label`, one role="tab" button per name with aria-selected, and the
 *  selected tab's content in a role="tabpanel" named by that tab (tests read getByRole('tabpanel', { name })).
 *  `selected`/`onSelect` keep the choice in the page state or the URL, so a link can open a given tab. */
export function Tabs({ label, names, selected, onSelect, children, className }:
    { label: string; names: string[]; selected: string; onSelect: (name: string) => void; children: ReactNode;
      className?: string }) {
  const id = useId();
  const index = Math.max(0, names.indexOf(selected));
  return (
    <div className={className}>
      <div role="tablist" aria-label={label} className="mb-3 flex flex-wrap gap-2 border-b border-gray-200">
        {names.map((name, position) => (
          <button key={name} type="button" role="tab" id={`${id}-tab-${position}`} aria-selected={position === index}
            aria-controls={`${id}-panel`} onClick={() => onSelect(name)}
            className={(position === index ? "border-b-2 border-blue-600 text-blue-700 " : "text-gray-600 ")
              + "px-3 py-2 text-sm font-medium"}>{name}</button>
        ))}
      </div>
      <div role="tabpanel" id={`${id}-panel`} aria-labelledby={`${id}-tab-${index}`}>{children}</div>
    </div>
  );
}

/** A modal dialog: role="dialog" named by its title, focused on open, closed by Escape. */
export function Dialog({ title, onClose, children, className }:
    { title: string; onClose?: () => void; children: ReactNode; className?: string }) {
  const id = useId();
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    box.current?.querySelector<HTMLElement>("input, select, textarea, button")?.focus();
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") onClose?.(); };
    document.addEventListener("keydown", escape);
    return () => document.removeEventListener("keydown", escape);
  }, [onClose]);
  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/30">
      <div ref={box} role="dialog" aria-modal="true" aria-labelledby={id}
        className={className ?? "max-h-[90vh] w-full max-w-lg overflow-auto rounded bg-white p-6 shadow-xl"}>
        <h2 id={id} className="mb-4 text-lg font-semibold">{title}</h2>
        {children}
      </div>
    </div>
  );
}

/** A button that switches a state on and off: aria-pressed tells which (pin, favourite, vote). */
export function ToggleButton({ pressed, onToggle, children, label, className }:
    { pressed: boolean; onToggle: () => void; children?: ReactNode; label?: string; className?: string }) {
  return (
    <button type="button" aria-pressed={pressed} aria-label={label} onClick={onToggle}
      className={className ?? `rounded px-3 py-1 ${pressed ? "bg-blue-600 text-white" : "border border-gray-300"}`}>
      {children ?? label}
    </button>
  );
}

export type SortState<K extends string> = { key: K; direction: "ascending" | "descending" } | null;

const compare = (a: unknown, b: unknown) =>
  typeof a === "number" && typeof b === "number" ? a - b
    : String(a ?? "").localeCompare(String(b ?? ""), "en", { numeric: true });

/** Rows sorted by one column; sortBy(key) sorts ascending, then toggles the direction. */
export function useSort<T, K extends string>(rows: readonly T[], value: (row: T, key: K) => unknown,
    initial: SortState<K> = null) {
  const [sort, setSort] = useState<SortState<K>>(initial);
  const sorted = useMemo(() => {
    if (!sort) return [...rows];
    const factor = sort.direction === "ascending" ? 1 : -1;
    return [...rows].sort((a, b) => factor * compare(value(a, sort.key), value(b, sort.key)));
  }, [rows, sort, value]);
  const sortBy = (key: K) => setSort(current => current?.key === key
    ? { key, direction: current.direction === "ascending" ? "descending" : "ascending" }
    : { key, direction: "ascending" });
  return { sorted, sort, sortBy };
}

/** A column header that sorts: the columnheader and its button are both named by the label. */
export function SortHeader<K extends string>({ label, column, sort, onSort, className }:
    { label: string; column: K; sort: SortState<K>; onSort: (key: K) => void; className?: string }) {
  const active = sort?.key === column;
  return (
    <th scope="col" aria-sort={active ? sort!.direction : "none"} className={className ?? "px-2 py-1 text-left"}>
      <button type="button" onClick={() => onSort(column)} className="font-semibold">{label}</button>
    </th>
  );
}

export type Suggestion = { value: string; label: string; keywords?: string[] };

/** A text field that proposes matching choices as buttons named by their full label
 *  ("Lyon (LYS)"). Matching ignores case and accents and looks inside the label, the value and
 *  the keywords, so a partial entry ("ly") finds its choice. Choosing fills the field with the value. */
export function SuggestField({ label, value, onChange, suggestions, placeholder, className, limit = 8 }:
    { label: string; value: string; onChange: (value: string) => void; suggestions: readonly Suggestion[];
      placeholder?: string; className?: string; limit?: number }) {
  const id = useId();
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  // Closes when the user works elsewhere: two open lists (one per field) showed the same choice twice and
  // a test clicking it by name found two buttons.
  useEffect(() => {
    if (!open) return;
    const outside = (event: Event) => {
      if (box.current && !box.current.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", outside);
    document.addEventListener("focusin", outside);
    return () => {
      document.removeEventListener("mousedown", outside);
      document.removeEventListener("focusin", outside);
    };
  }, [open]);
  const fold = (text: string) => text.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
  const query = fold(value.trim());
  const matches = query ? suggestions.filter(item =>
    [item.label, item.value, ...(item.keywords ?? [])].some(text => fold(text).includes(query))).slice(0, limit) : [];
  const exact = matches.length === 1 && matches[0].value === value;
  return (
    <div ref={box} className={className ?? "relative"}>
      <label htmlFor={id} className="block font-medium">{label}</label>
      <input id={id} type="text" value={value} placeholder={placeholder ?? label} autoComplete="off"
        className="block w-full rounded border border-gray-300 px-3 py-2"
        onChange={event => { onChange(event.target.value); setOpen(true); }}
        onKeyDown={event => { if (event.key === "Escape") setOpen(false); }} />
      {open && matches.length > 0 && !exact ? (
        <ul className="absolute z-20 mt-1 w-full rounded border border-gray-300 bg-white shadow">
          {matches.map(item => (
            <li key={item.value}>
              <button type="button" className="block w-full px-3 py-1 text-left hover:bg-blue-50"
                onClick={() => { onChange(item.value); setOpen(false); }}>{item.label}</button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

/** "MM:SS" (or "H:MM:SS" from one hour) of a duration in milliseconds. */
export function formatDuration(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000));
  const hours = Math.floor(total / 3600), minutes = Math.floor((total % 3600) / 60), seconds = total % 60;
  const two = (n: number) => String(n).padStart(2, "0");
  return hours ? `${hours}:${two(minutes)}:${two(seconds)}` : `${two(minutes)}:${two(seconds)}`;
}

/** The time left until a deadline the SERVER stored (ms since epoch), so it keeps counting down across
 *  reloads. role="timer" named by `label`; its text is only the duration. `onExpire` runs once at zero. */
export function Countdown({ deadline, label = "Time remaining", onExpire, className }:
    { deadline: number; label?: string; onExpire?: () => void; className?: string }) {
  const current = useNow(1000);
  const left = deadline - current;
  const fired = useRef(false);
  useEffect(() => {
    if (left <= 0 && !fired.current) {
      fired.current = true;
      onExpire?.();
    }
  }, [left, onExpire]);
  return <span role="timer" aria-label={label} className={className}>{formatDuration(left)}</span>;
}

/** A button that opens a menu (an account menu, a user menu): role="menu" named by `menuLabel` holding
 *  `children`: a plain <a>/<Link> for an entry that opens a page (no role: it stays a link), a
 *  <button role="menuitem"> for an action such as Log out. Closes on Escape, on an outside click and once an entry
 *  is chosen. */
export function MenuButton({ label, children, menuLabel, className }:
    { label: ReactNode; children: ReactNode; menuLabel?: string; className?: string }) {
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const outside = (event: Event) => { if (box.current && !box.current.contains(event.target as Node)) setOpen(false); };
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", outside);
    document.addEventListener("keydown", escape);
    return () => { document.removeEventListener("mousedown", outside); document.removeEventListener("keydown", escape); };
  }, [open]);
  return (
    <div ref={box} className={className ?? "relative inline-block"}>
      <button type="button" aria-haspopup="menu" aria-expanded={open} onClick={() => setOpen(!open)}>{label}</button>
      {open ? (
        <div role="menu" aria-label={menuLabel} onClick={() => setOpen(false)}
          className="absolute right-0 z-30 mt-1 flex min-w-[10rem] flex-col rounded border border-gray-200 bg-white py-1 shadow-lg">
          {children}
        </div>
      ) : null}
    </div>
  );
}

