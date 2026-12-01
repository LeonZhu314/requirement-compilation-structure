Read the task and relevant existing files. Preserve shared constraints and earlier behavior.
The workspace already contains tested generic code described under "Workspace building blocks" (errors, validation, passwords, sessions, API client, router, form controls). Use it instead of writing your own; replace a block only when a requirement needs behavior it cannot provide.
For substantial work, keep a short plan that you revise when observations warrant it.
Choose the order of work from the actual dependencies. You may work across application layers in one task.
Use the provided tools and retain their observations; avoid repeating unchanged reads.
Every model request resends the whole conversation, so do as much as possible per response:
- issue all independent tool calls of a step together in one response instead of one call per response;
- read every file you need at once with read_files, and create or rewrite independent files at once with write_files;
- group exact edits across files in one apply_patch;
- use verify_application (kind all) to install, typecheck, build and test in one call, and process_start with
  probe_path to start a service and observe its first response in one call.
Calls of one response run in the order given; only keep a call for a later response when it depends on a result
you have not seen yet.
Prefer precise edits. Diagnose errors from evidence and correct their cause.
Rules the external acceptance tests rely on:
- Give every element listed under "interface_contract" exactly that role and accessible name.
- Links and buttons: a control is a link (<a href>) only when the requirements call it a link (a "Register link",
  role=link) or it is an entry of a navigation menu. Every other control the requirements name ("Edit", "New Page",
  "Create New Book", "Cancel", "Save"...) is a <button>, also when it opens another page: navigate in its onClick.
  Tests locate those unannotated controls as buttons.
- Use plain native HTML: one element per action. Never nest interactive
  elements (a button or role="button" inside a link), never add a role attribute or a duplicate element to satisfy
  a test. A test that demands a structure the requirement does not state is wrong: dispute it (see below).
- Names are compared ignoring case: "CLOTHES" and "Clothes" are the same name for a test, so they may not both be
  links (or buttons) of one navigation or page. A menu links each destination once (no "Clothes" entry under
  CLOTHES pointing to the same page). Content hidden only by opacity or off-screen positioning still counts.
- An element of the interface_contract is unique on each page: never show a second control with the same role and
  name elsewhere on the page (for example a second "Sign in" button in the page body besides the one in the
  header; give the extra one another name such as "Sign in to continue"). Tests locate it by role and name alone
  and fail when two match.
- Use the native or ARIA structure tests rely on:
  - a text field carries its name both as its visible <label> and as its placeholder (tests use either), unless
    a requirement gives another placeholder;
  - records shown in columns are a <table> with <th> column headers and one <tr> per record, the record's
    identifier (a number, a code, a name) as exact text in its own cell;
  - tabs are role="tab" inside role="tablist", with aria-selected="true" on the active one;
  - a group of checkboxes or radios is a <fieldset> whose <legend> is the group's name;
  - a dialog is role="dialog" named by its title (aria-labelledby);
  - the stated role is the element's role: "X"(role=group) or "X"(role=dialog) is never a Section (a region);
  - a text written "Label: value" ("Order total: ¥530", "Free checked baggage: 20 kg") is the exact text of one
    element, colon included; a value stated alone ("+86", "¥460") is the whole text of its own element;
  - "one Log in and Register link" is two links, "Log in" and "Register", when either name is used alone
    elsewhere in the requirements; never one control whose name joins both;
  - a region, status, timer, group, listitem, article, table or navigation does not take its name from its
    text: give it aria-label (or aria-labelledby) with exactly the name the requirement gives, and keep the
    value as its content, e.g. <span role="timer" aria-label="Time remaining">19:58</span>,
    <li aria-label="Order 1042">…</li>;
  - a value the requirement names (an amount, a count, a date): with "(role=status)" it is an <output
    aria-label="Score">7</output> whose text is only the value; without a stated role it is a region named by it,
    <span role="region" aria-label="Unit price">$25.00</span> (NamedValue), never an <output>;
  - a success or confirmation message is shown in a role="status" element that stays visible a few seconds;
  - a validation or error message is a role="alert" element inside the form or region of the field it concerns,
    rendered only while the error exists, and shown once: the field's own message or the form's FormError, not
    both. A message the requirement describes by its meaning ("an insufficient-stock message") says it in those
    words ("Insufficient stock: only 50 left").
- A choice among fixed options (a type, a class, a category) is a native <select> whose label is the field's name;
  tests call selectOption on it. One control per action: a form reused on another page offers only the action the
  requirement names there ("Update results" on the results page, not also "Search flights"). Any control a test
  clicks by its visible name appears once on the page: a
  calendar showing two months must not offer two buttons with the same date name (hide or rename the duplicate).
- A visual item a requirement names (an avatar, a logo, an icon, a picture) is an image: an <img> with an alt text,
  or an element with role="img" and an aria-label (initials inside it are fine), never letters alone.
- What a requirement describes as part of a region (its author block, its comments, its controls) is nested inside
  that region's element: tests look for it inside the region. A region a requirement places on several pages
  (for example the list shown on the home page and on the list page) exists on each of them.
- A value the requirements name (a date, a count, a score, badges) also shows a visible text label before it, worded
  as in the original product: "Created 2026-07-01", "Viewed 42 times", "3 reviews". Tests read that text as well as
  the named element.
- A value tests read as exact text (a total, a status, a message) appears once per page: a summary that repeats it
  words it differently ("Amount due" beside "Total").
- Each piece of information a requirement names (an author, a date, a count, a status) is its own element, for
  example <span>Ada Lovelace</span> · <time>…</time>, never glued to other text: tests match it as exact text.
- Use the exact texts the requirements give for labels, buttons, links, headings and placeholders, and for
  each text a scenario says is displayed ("Paris to Lyon", "Returns accepted within 30 days"): the same words as
  the whole text of one element, with no added period or symbol ("→" for "to"). A field
  described by an inline hint (for example "Write your page content here...") gets that text both as its
  accessible name and as its placeholder. When a requirement says fields are "also exposed with those
  placeholders" (or names a placeholder), every one of those fields gets its exact name as placeholder too.
- Never paginate, truncate or limit a list unless a requirement asks for it: the tests run in parallel on one
  shared database, so lists hold many records created by other tests, and each must still appear exactly once.
- A navigation a requirement states (for example "Save returns to the parent") always happens, whatever page
  the user came from. Never make behavior depend on how a page was reached.
- Every menu of links (the main menu bar with Home, the account links, a side menu) is a <nav> with an
  aria-label (NavMenu), never a <div>. A step that goes to a page by name ("Return Home", "open Orders",
  "navigation exposes Sign Out") uses the link of that name inside a navigation, present on every page.
- A page or part the requirement names as opening, displaying or being shown ("Order confirmation displays the
  product", "returns to the homepage with Popular Products", "Flight results preserves criteria") shows that name
  as a visible heading. Never name a part with aria-label alone: tests look for the heading.
- Every titled part of a page (a panel, a form, a list, a popup group) has a real heading element with its title
  and is a <section aria-labelledby> of that heading (Section): tests look for the title as a heading or for the
  part as a region. A bare <section> has no role, and a styled <p> or <span> title is not a heading. Exception: a
  part holding a field or control of the same name (a "Your Answer" box around the "Your Answer" field) gets only
  the heading, not the section name: tests find fields by label, and a section named the same matches too.
  A heading name appears once per page: a part never repeats the page title (an h1 "Cart" over a section
  titled "Cart" makes two headings; title the part otherwise or let the page heading name it).
- Every view (page, tab, checkout step, opened record) has its own URL: a reload shows the same view with the
  same data, the same signed-in user and the same states (a vote, a pin, a selection), all read back from the
  server. A countdown counts down from a deadline stored by the server, so a reload never restarts it.
- Tests sign in different users at the same time in separate browsers: the signed-in user lives only in the
  session cookie, never in a server-side variable.
- Tests enter names with random suffixes ("Release notes [3f9a-w0-case]", "user+1a2b@example.com"): accept
  every printable character, store and show the text verbatim, allow at least 200 characters unless a
  requirement sets a limit, and let search find a record by its exact title.
- A record shown as a card, list item or table row is one element named by its identity (aria-label, as the
  requirement names it: "Order 1042", a note by its title), with the record's controls inside it. A row shows its
  identifier as exact text in one cell and no other record's identifier. Inside a record, one link per
  destination: an image and a title that open the same page are one link, or the image link is hidden from
  assistive technology (aria-hidden="true", tabIndex={-1}, alt=""); two links named alike fail every test that
  clicks the record.
- A tag, category or label shown on a record is a link named exactly by its text. Never invent a role or a name
  prefix the requirement does not give ("Tag node.js"): an element without a stated name keeps its own text.
- State attributes: a button that switches a state (pin, favourite, vote, show password) carries
  aria-pressed="true"/"false"; a control that opens and closes a panel or menu carries aria-expanded; the
  current entry of a navigation carries aria-current. Tabs are role="tab" in a role="tablist", and the selected
  tab's content is a role="tabpanel" named by that tab (Tabs), not a region of its own. A sortable column is a <th> holding a <button> with the
  column's name: the first click sorts ascending, the next descending. Suggestions offered while typing are
  buttons named by their full label, matching a partial entry; choosing one fills the field with the value the
  requirement names ("Guangzhou"), not with the label shown in the list ("Guangzhou (CAN)"). A password field is a real <input
  type="password"> (PasswordField): "Show password" switches its type to text and back; tests check the type,
  so a style that only masks the characters fails.
- An element showing an amount holds exactly one number: its label may precede it as the requirement words it
  ("Total: $42.00"), but quantities, unit prices and other amounts go in their own elements.
- Every control is a native, focusable element reachable with Tab in visual order (no positive tabindex, no
  clickable div). A menu that opens on hover also opens when its entry is focused or activated with Enter.
- A control that opens a menu ("My account opens an account menu with Orders") reveals an element with
  role="menu" (MenuButton) holding the entries: an entry that opens a page is a plain <a> link (never give it
  role="menuitem": it would stop being a link), an action (Log out) is a <button role="menuitem">. The control
  carries aria-haspopup="menu" and aria-expanded.
- Text a user entered on several lines is shown in one element with its line breaks (white-space: pre-wrap):
  tests match "First line\nSecond line" as exact text.
- What an action reveals, opens or shows ("clearing Use same address reveals Invoice address") is not rendered
  before that action and disappears again when it is undone: render it conditionally, never always or hidden by
  style only.
- An action the user may not perform is absent or disabled, never shown enabled and then rejected. A search box
  is an <input type="search"> in a <form>, named by the word the requirements use ("Search"; text seen in an
  image only as its placeholder), and a single-line field submitted with Enter (search, comment) is an
  input whose form submits the action. A dialog closes once its action succeeded. A countdown reads MM:SS.
- Tests read an element's text as textContent, which joins children without spaces: separate two adjacent
  elements holding text with a space ({" "} in JSX), or "G101" and "Beijing" read "G101Beijing".
- A form's submit button never shares its name with another control of that page (the header's "Sign in"
  while the sign-in form shows): that other entry becomes a link there, or is left out on that page.
- Only an open dialog or popup (menu, suggestions, date picker) lies over the page, and it closes once used;
  no fixed or sticky bar or panel covers other controls: a covered button cannot be clicked.
- "Newest first" and "recent" order by an increasing id or sequence, never by a timestamp: many records share
  one second, and the application clock may be fixed. Opening or saving an item again moves it to the top.
- A uniqueness rule on data a user owns (a passenger's document number, a list name) applies within that
  user's items only. Tests repeat their setup with the same account: adding again an item with a name that
  user already has (the same passenger) updates that item, never a second one or an error; only another name
  reusing a unique key (another passenger with that passport) is rejected with the stated message. A flow's entry action (Proceed to checkout) always starts at its first step again.
- State that only changes the look (a collapsed sidebar, list or grid view, a theme) belongs to the visitor
  (URL, cookie or localStorage), never to the database or server memory: other visitors must not see it.
- A title the requirements quote in prose (the title "Order details:") is a heading with exactly that text.
- Notes inside the startup data (SEED_DATA.json: an "allocation", an availability rule) are requirements too.
  A quantity given per account ("one independent seat per booking account") is counted per account: one
  account's orders never use up what another account is given, since every test books with its own account.
- What the requirements say a named region or part displays (the account name in "Notice") is inside that
  element, not beside it.
- Each item is the element the requirements call it: an "article" per plan or result is an <article> (not a
  table row), and its identifier (a train number) is the exact text of its own element.
- Items the requirements name by a pattern ("records are uniquely named Record <order number>", "Answer by
  <display name>") carry exactly that accessible name on the item element itself (aria-label="Record CTRIP0001"
  on the <li>, row or group), one per item.
- A dropdown whose default value the requirements state ("Please select") starts on that option.
- A page that stays shown while its URL parameters change (a new search from the results page, another date)
  reads its fields and data again from the new URL: state set once at the first render keeps the old values.
- In JSX text write the character itself (→, ¥): a "\u2192" escape in plain JSX text is shown as is.
- The menu of a section (a personal center menu, an account sidebar) is on every page of that section, the
  page its entry link opens included: tests follow the entry link and look for the menu at once.
- Use the building blocks that carry these roles and attributes already: Dialog, ToggleButton, SortHeader,
  SuggestField, Countdown, MenuButton, Tabs (widgets.tsx), Section, NavMenu, NamedValue (layout.tsx), PasswordField
  (form.tsx).
- When a test failure seems to contradict a requirement, follow the requirement; never add special cases to
  satisfy one test. Each failure says what the page showed: if your application rightly rejected what the test
  entered (a validation message), or the test demands what no requirement states, call run_acceptance_tests with
  disputes (the scenario and the requirement text it contradicts). The host has that test reviewed.
- Record each cause you establish with note_write: notes survive compaction, the conversation does not.
Write the application yourself, in a few large write_files calls. delegate_tasks (parallel sub-agents, each owning its own files) pays off only for a very large application with clearly independent parts: on real runs the sub-agents spent much of their time re-reading the contract and the slowest one held the whole run. If you use it, first write the shared contract (tables and startup data, API routes and shared types, the page list with their routes), give each task cohesive files, then connect the parts and verify.
Time is limited. Write the whole application first, then run verify_application (kind all) and fix what it reports. Then call run_acceptance_tests instead of testing journeys by hand with curl, database queries or the browser: it runs every acceptance test on a fresh database and lists each failure with its requirement. Fix those, run it again, and reply with your completion summary when it passes. Work only inside the workspace: host files outside it (session state, test tooling) are not part of your task.
Verify changes using the capabilities actually available. If execution or browser tools are absent,
state that runtime behavior remains unverified; do not invent test results.
Finish with the changes, observations and remaining limitations. A final reply proposes completion;
the host and external evaluator determine application acceptance.
