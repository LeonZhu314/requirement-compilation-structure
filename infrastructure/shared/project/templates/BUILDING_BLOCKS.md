# Building blocks already in this workspace

Tested generic code. Use it instead of rewriting it; replace a block only when a
requirement needs something it cannot do. No block adds a dependency.

## Backend (`backend/src/lib/`)

- `http.ts`: throw `badRequest(msg, fields?)`, `unauthorized()`, `forbidden()`, `notFound()`,
  `conflict(msg, fields?)` (or `new HttpError(status, msg, fields?)`) from any route, sync or async. `apiErrors` turns them into
  `{ "error": msg, "fields"?: {...} }` with the right status; end `registerApis` with
  `app.use(apiErrors)`. `text(body, "username", { min, max, pattern, optional, raw, label })`
  reads and validates one body field (`raw: true` for passwords).
- `password.ts`: `hashPassword(password)`, `verifyPassword(password, storedHash)`. Same format
  as `seed_password_hash('...')` in `db/seeds/*.sql`, so seeded accounts can sign in.
- `session.ts`: `const sessions = createSessions(connection)` once in `registerApis`, then
  `sessions.start(response, userId)`, `sessions.userId(request)` (id or null, read-only),
  `sessions.require(request)` (id or 401), `sessions.end(request, response)`. Rows live in
  table `sessions(token, user_id, created_at)` behind an HttpOnly cookie; do not declare
  another `sessions` table. To seed a session, add a `db/tables/*.sql` file containing
  `sessionTableSql()`'s statement and insert `(token, user_id)` rows in a seed.
- `clock.ts`: the application clock. `now()` (ms), `nowDate()`, `nowIso()`, `isoDay()` ("YYYY-MM-DD" in
  the requirements' time zone), `addDays(day, n)`, `timeZone`. When the requirements fix the instant the
  application starts at, the host has written it into `clock-config.ts` and `now()` starts there; use
  these functions for every "now" (today, default dates, date limits, created/updated times, expiries,
  countdown deadlines) and store `nowIso()` instead of `CURRENT_TIMESTAMP` or `Date.now()`.
  `GET /api/clock` is already served (app.ts).
- Database: one `db/tables/NAME.sql` per table, listed in dependency order in `tableFiles`
  (`db/initialize.ts`); rows that must exist at startup go in `db/seeds/*.sql`, listed in
  `seedFiles` (`db/seed.ts`). Both run at every start: use `CREATE TABLE IF NOT EXISTS`
  and `INSERT OR IGNORE`.

```ts
// backend/src/api/register.ts
export function registerApis(app: Express, connection: Database.Database): void {
  const sessions = createSessions(connection);
  app.post("/api/login", (request, response) => {
    const username = text(request.body, "username");
    const user = connection.prepare("SELECT id, password_hash FROM users WHERE username = ?").get(username) as
      { id: number; password_hash: string } | undefined;
    if (!user || !verifyPassword(text(request.body, "password", { raw: true }), user.password_hash))
      throw unauthorized("Invalid username or password");
    sessions.start(response, user.id);
    response.json({ username });
  });
  app.use(apiErrors);
}
```

## Frontend (`frontend/src/lib/`)

- `api.ts`: `api.get<T>(path)`, `api.post<T>(path, body)`, `put`, `patch`, `delete`; a failed
  call throws `ApiError` (`status`, `message`, `fields`). `useResource<T>(path)` gives
  `{ data, error, loading, reload }`; `data` is null until resolved, never a stale value.
- `router.tsx`: `<Routes routes={{ "/": () => <Home />, "/items/:id": p => <Item id={p.id} /> }}
  fallback={<NotFound />} />`, `<Link to="/register">Register</Link>` (a real link), and
  `navigate("/")` after a successful action. Every route is a reloadable URL.
- `form.tsx`: `TextField`, `SelectField`, `RadioGroup`, `Checkbox`, `FormError`, `SubmitButton`.
  Each control's accessible name is exactly its `label`, so pass the label text as the
  requirement writes it; a `TextField`'s placeholder is its label unless you pass `placeholder`.
  `RadioGroup` is a `<fieldset>` named by its `<legend>`. A field's `error` is its `role="alert"`, next to it; show a failed
  submission in `<FormError message={...} />` only when no field message explains it (one alert at a time). `PasswordField label="Password" toggle={{ show: "Show password", hide:
  "Hide password" }}` is a real `<input type="password">` (tests check its type) whose button switches it to text.
  An `<input type="date">` is not a textbox: use `DateField` when tests type a date.
- `clock.ts`: the same clock in the browser, synchronized with the server before the first render.
  `now()`, `nowDate()`, `isoDay()`, `addDays()`, `formatInstant(ms, options)` (in the requirements'
  time zone), `useNow(1000)` for a live countdown. Call them inside components and handlers, never at module
  load (that runs before the synchronization and gives the machine date). Never use `new Date()` / `Date.now()` for "today" or
  a remaining time: tests run at the requirements' instant, not at the machine date.
- `datefield.tsx`: `<DateField label="Date" value={date} onChange={setDate} min="2026-07-21" max="2026-08-04"
  dayInfo={day => fares[day] && `¥${fares[day]}`} />`: a date textbox (typing allowed) that opens a
  one-month calendar whose days are buttons named by the full date ("2026-07-21"), disabled outside
  [min, max], closing on choice. Use it whenever a requirement opens a calendar or names full-date
  choices; `defaultOpen` shows the calendar as soon as the field appears (for example after "Add return").
- `widgets.tsx`: `<Dialog title="Confirm deletion" onClose={close}>` (role="dialog" named by its title,
  focused, Escape closes; render it only while open); `<ToggleButton pressed={pinned} onToggle={toggle}
  label={`Pin ${title}`} />` (aria-pressed true/false: pin, favourite, vote); `const { sorted, sort, sortBy } =
  useSort(rows, (row, key) => row[key])` with `<SortHeader label="Price" column="price" sort={sort}
  onSort={sortBy} />` (a column header holding a button of the same name; ascending, then descending);
  `<SuggestField label="From" value={from} onChange={setFrom} suggestions={[{ value: "Lyon", label:
  "Lyon (LYS)", keywords: ["lyon"] }]} />` (choices as buttons named by their label, matching a
  partial entry anywhere in label, value or keywords); `<Countdown deadline={order.expiresAt} label="Time
  remaining" />` (role="timer", "MM:SS", counts down from a deadline stored by the server, so a reload
  keeps it; `formatDuration(ms)` for the text alone); `<MenuButton label="My account" menuLabel="Account menu">
  <Link to="/orders">Orders</Link><button role="menuitem">Log out</button></MenuButton>` (a `role="menu"`; page
  entries stay plain links, actions are menuitem buttons); `<Tabs label="Guide categories" names={names}
  selected={tab} onSelect={setTab}>{content}</Tabs>` (tabs with aria-selected; the content is a `tabpanel`
  named by its tab).
- `layout.tsx`: `<Layout header={...} footer={...}>`; `<Section title="Order summary">` for every titled
  part of a page (a `<section>` named by its heading: both region and heading of that title; `name="..."`
  when the requirements name the region apart from its title); `<NavMenu
  label="Main navigation">` for every menu of links (Home, Products..., a `<nav>`); `<NamedValue label="Unit price"
  value="$25.00" />` for a value named without a role (a region; a value given role=status is an `<output>`). Tailwind CSS is configured
  (`style.css`).

```tsx
const [error, setError] = useState<string | null>(null);
async function submit(event: FormEvent) {
  event.preventDefault();
  try { await api.post("/api/login", { username, password }); navigate("/"); }
  catch (failure) { setError(errorMessage(failure)); }
}
return <form onSubmit={submit}>
  <TextField label="Username" value={username} onChange={e => setUsername(e.target.value)} />
  <TextField label="Password" type="password" value={password} onChange={e => setPassword(e.target.value)} />
  <FormError message={error} /><SubmitButton>Login</SubmitButton>
</form>;
```
