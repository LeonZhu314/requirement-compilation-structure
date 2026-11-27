# keep — spécifications REQ

Fichiers sources regroupés : 16.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
// requirement: REQ-1.1
import { test, expect, action, openHome } from './helpers';

test('REQ-1.1: Open the workspace', async ({ page }) => {
  await openHome(page);
  const sidebar = page.getByRole('navigation', { name: 'Sidebar', exact: true });
  await expect(sidebar).toBeVisible();
  await expect(action(page, 'Toggle sidebar')).toHaveAttribute('aria-expanded', 'true');
  for (const name of ['Notes', 'Reminders', 'Archived', 'Trash', 'Edit Labels']) {
    await expect(action(sidebar, name)).toBeVisible();
  }
  await expect(action(sidebar, 'Notes')).toHaveAttribute('aria-current', 'true');
  await expect(page.getByRole('searchbox', { name: 'Search', exact: true })).toBeVisible();
  await expect(action(page, 'Settings menu')).toBeVisible();
  await expect(action(page, 'List view')).toBeVisible();
});

test('REQ-1.1: Collapse and expand the sidebar', async ({ page }) => {
  await openHome(page);
  const sidebar = page.getByRole('navigation', { name: 'Sidebar', exact: true });
  const toggle = action(page, 'Toggle sidebar');
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'false');
  await expect(sidebar.getByText('Notes', { exact: true })).toBeHidden();
  for (const name of ['Notes', 'Reminders', 'Archived', 'Trash']) {
    await expect(action(sidebar, name)).toBeVisible();
  }
  await toggle.click();
  await expect(toggle).toHaveAttribute('aria-expanded', 'true');
  await expect(sidebar.getByText('Notes', { exact: true })).toBeVisible();
});
```

## REQ-2.1.spec.ts

Source : `tests/REQ-2.1.spec.ts`

```typescript
// requirement: REQ-2.1
import { test, expect, note, section, openHome, createNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.1: Separate pinned and regular notes', async ({ page }, info) => {
  await openHome(page);
  const pinned = identity(info, 'Sprint goals');
  const regular = identity(info, 'Groceries');
  await createNote(page, pinned, 'Finish the sprint', { pinned: true });
  await createNote(page, regular, 'Milk and bread');
  await expect(section(page, 'Pinned notes')).toHaveCount(1);
  await expect(section(page, 'Other notes')).toHaveCount(1);
  await expect(section(page, 'Pinned notes').getByRole('region', { name: pinned, exact: true })).toHaveCount(1);
  await expect(section(page, 'Other notes').getByRole('region', { name: regular, exact: true })).toHaveCount(1);
  await expect(section(page, 'Other notes').getByRole('region', { name: pinned, exact: true })).toHaveCount(0);
  await expect(section(page, 'Pinned notes').getByRole('region', { name: regular, exact: true })).toHaveCount(0);
  await expect(note(page, pinned)).toHaveCount(1);
  await expect(note(page, regular)).toHaveCount(1);
});
```

## REQ-2.2.spec.ts

Source : `tests/REQ-2.2.spec.ts`

```typescript
// requirement: REQ-2.2
import { test, openHome, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.2: Autosave on closing the editor', async ({ page }, info) => {
  await openHome(page);
  await createNote(page, identity(info, 'New note'), 'First line\nSecond line');
});

test('REQ-2.2: Keep a created note after reload', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Persistent note');
  await createNote(page, title, 'Saved personal content');
  await page.reload();
  await expectNote(page, title, 'Saved personal content');
});
```

## REQ-2.3.spec.ts

Source : `tests/REQ-2.3.spec.ts`

```typescript
// requirement: REQ-2.3
import { test, expect, action, note, editor, openHome, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.3: Save an edited note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Project ideas');
  await createNote(page, title, 'Initial editable content');
  await action(note(page, title), `Open ${title}`).click();
  await expect(editor(page).getByRole('textbox', { name: 'Title', exact: true })).toHaveValue(title);
  const content = editor(page).getByRole('textbox', { name: 'Content', exact: true });
  await expect(content).toHaveValue('Initial editable content');
  await content.fill('Updated editable content');
  await action(editor(page), 'Close').click();
  await expect(editor(page)).toBeHidden();
  await page.reload();
  await expectNote(page, title, 'Updated editable content');
  await expect(note(page, title).getByText('Initial editable content', { exact: true })).toHaveCount(0);
});
```

## REQ-2.4.spec.ts

Source : `tests/REQ-2.4.spec.ts`

```typescript
// requirement: REQ-2.4
import { test, expect, action, note, notice, openHome, navigate, createNote, deleteNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.4: Move a deleted note to Trash', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Delete me 2.3.1');
  await createNote(page, title, 'Deletion preserves this content');
  await deleteNote(page, title);
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await expect(action(notice(page, 'Note deleted'), 'Undo')).toBeVisible();
  await expect(note(page, title)).toBeHidden();
  await navigate(page, 'Trash');
  await expectNote(page, title, 'Deletion preserves this content');
});

test('REQ-2.4: Undo deletion', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Delete me 2.3.2');
  await createNote(page, title, 'Undo restores this content');
  await deleteNote(page, title);
  await action(notice(page, 'Note deleted'), 'Undo').click();
  await expect(notice(page, 'Action undone')).toBeVisible();
  await expectNote(page, title, 'Undo restores this content');
  await navigate(page, 'Trash');
  await expect(note(page, title)).toBeHidden();
});

test('REQ-2.4: Dismiss deletion notifications', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Manual dismissal');
  await createNote(page, title, 'Dismissal preserves deleted content');
  await deleteNote(page, title);
  await action(notice(page, 'Note deleted'), 'Dismiss notification').click();
  await expect(notice(page, 'Note deleted')).toBeHidden();
  await expect(note(page, title)).toBeHidden();
  await navigate(page, 'Trash');
  await expectNote(page, title, 'Dismissal preserves deleted content');
  await page.reload();
  await expectNote(page, title, 'Dismissal preserves deleted content');
});
```

## REQ-2.5.spec.ts

Source : `tests/REQ-2.5.spec.ts`

```typescript
// requirement: REQ-2.5
import { test, expect, action, note, section, openHome, navigate, createNote, deleteNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.5: Keep a deleted note in Trash after reload', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Trash persistence');
  await createNote(page, title, 'Deleted content survives reload');
  await deleteNote(page, title);
  await navigate(page, 'Trash');
  await page.reload();
  await expect(section(page, 'Deleted notes')).toBeVisible();
  await expectNote(page, title, 'Deleted content survives reload');
  await navigate(page, 'Notes');
  await expect(note(page, title)).toBeHidden();
});

test('REQ-2.5: Show deleted notes separately', async ({ page }, info) => {
  await openHome(page);
  const deleted = identity(info, 'Delete me 2.3.3');
  const active = identity(info, 'Movie list');
  await createNote(page, deleted, 'Recently deleted content');
  await createNote(page, active, 'Active control content');
  await deleteNote(page, deleted);
  await navigate(page, 'Trash');
  await expect(section(page, 'Deleted notes')).toBeVisible();
  await expectNote(page, deleted, 'Recently deleted content');
  await expect(note(page, active)).toBeHidden();
});

test('REQ-2.5: Empty Trash without deleting active notes', async ({ page }, info) => {
  await openHome(page);
  const deletedA = identity(info, 'Empty trash A');
  const deletedB = identity(info, 'Empty trash B');
  const active = identity(info, 'Active control');
  await createNote(page, deletedA, 'Discard A');
  await createNote(page, deletedB, 'Discard B');
  await createNote(page, active, 'Keep active content');
  await deleteNote(page, deletedA);
  await deleteNote(page, deletedB);
  await navigate(page, 'Trash');
  await expectNote(page, deletedA, 'Discard A');
  await expectNote(page, deletedB, 'Discard B');
  await action(page, 'Empty Trash').click();
  // Confirmation is explicitly optional; observe either public outcome.
  const confirmation = page.getByRole('dialog', { name: 'Empty Trash', exact: true });
  await expect(confirmation.or(section(page, 'Deleted notes').filter({ hasNot: page.getByRole('region', { name: deletedA, exact: true }) }))).toBeVisible();
  if (await confirmation.isVisible()) await action(confirmation, 'Empty Trash').click();
  await expect(section(page, 'Deleted notes').getByRole('region')).toHaveCount(0);
  await page.reload();
  await expect(section(page, 'Deleted notes').getByRole('region')).toHaveCount(0);
  await navigate(page, 'Notes');
  await expectNote(page, active, 'Keep active content');
  await expect(note(page, deletedA)).toBeHidden();
  await expect(note(page, deletedB)).toBeHidden();
});
```

## REQ-2.6.spec.ts

Source : `tests/REQ-2.6.spec.ts`

```typescript
// requirement: REQ-2.6
import { test, expect, action, note, notice, section, openHome, navigate, createNote, archiveNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.6: Archive a note into its separate list', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Travel plans 2.5.1');
  const active = identity(info, 'Active archive control');
  await createNote(page, title, 'Trip itinerary');
  await createNote(page, active, 'Stay active');
  await archiveNote(page, title);
  await expect(action(notice(page, 'Note archived'), 'Undo')).toBeVisible();
  await navigate(page, 'Archived');
  await expect(section(page, 'Archived notes')).toBeVisible();
  await expectNote(page, title, 'Trip itinerary');
  await expect(note(page, active)).toBeHidden();
  await navigate(page, 'Notes');
  await page.reload();
  await expect(note(page, title)).toBeHidden();
  await expectNote(page, active, 'Stay active');
});

test('REQ-2.6: Undo archiving', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Travel plans 2.5.2');
  await createNote(page, title, 'Return this itinerary');
  await archiveNote(page, title);
  await action(notice(page, 'Note archived'), 'Undo').click();
  await expect(notice(page, 'Action undone')).toBeVisible();
  await expectNote(page, title, 'Return this itinerary');
  await navigate(page, 'Archived');
  await expect(note(page, title)).toBeHidden();
});

test('REQ-2.6: Unarchive the selected note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Travel plans 2.5.4');
  const other = identity(info, 'Other archived note');
  await createNote(page, title, 'Selected itinerary');
  await createNote(page, other, 'Other itinerary');
  await archiveNote(page, title);
  await archiveNote(page, other);
  await navigate(page, 'Archived');
  await expectNote(page, title, 'Selected itinerary');
  await expectNote(page, other, 'Other itinerary');
  await note(page, title).hover();
  await action(note(page, title), `Unarchive ${title}`).click();
  await expect(note(page, title)).toBeHidden();
  await expectNote(page, other, 'Other itinerary');
  await navigate(page, 'Notes');
  await page.reload();
  await expectNote(page, title, 'Selected itinerary');
  await expect(note(page, other)).toBeHidden();
});
```

## REQ-2.7.spec.ts

Source : `tests/REQ-2.7.spec.ts`

```typescript
// requirement: REQ-2.7
import { test, expect, action, note, openHome, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.7: Color an existing note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Garden tasks existing');
  await createNote(page, title, 'Water the herbs');
  await note(page, title).hover();
  await action(note(page, title), `Background color ${title}`).click();
  await action(page, 'Light green').click();
  await page.reload();
  await expectNote(page, title, 'Water the herbs');
  await note(page, title).hover();
  await expect(action(note(page, title), `Background color ${title}: Light green`)).toBeVisible();
});

test('REQ-2.7: Create a colored note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Garden tasks created');
  await createNote(page, title, 'Plant spring herbs', { green: true });
  await page.reload();
  await expectNote(page, title, 'Plant spring herbs');
  await note(page, title).hover();
  await expect(action(note(page, title), `Background color ${title}: Light green`)).toBeVisible();
});
```

## REQ-2.8.spec.ts

Source : `tests/REQ-2.8.spec.ts`

```typescript
// requirement: REQ-2.8
import { test, expect, note, openHome, navigate, createNote, createLabel, assignLabels, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.8: Assign multiple labels and filter by either', async ({ page }, info) => {
  await openHome(page);
  const work = identity(info, 'Work');
  const personal = identity(info, 'Personal');
  const title = identity(info, 'Team retro add label');
  await createLabel(page, work);
  await createLabel(page, personal);
  await createNote(page, title, 'Retro decisions');
  await assignLabels(page, title, [work, personal]);
  await page.reload();
  for (const label of [work, personal]) {
    await expect(note(page, title).getByText(label, { exact: true })).toBeVisible();
    await navigate(page, label);
    await expectNote(page, title, 'Retro decisions');
  }
});

test('REQ-2.8: Remove an assigned label', async ({ page }, info) => {
  await openHome(page);
  const work = identity(info, 'Work');
  const title = identity(info, 'Team retro remove label');
  const control = identity(info, 'Other Work note');
  await createLabel(page, work);
  await createNote(page, title, 'Remove membership', { labels: [work] });
  await createNote(page, control, 'Keep membership', { labels: [work] });
  await assignLabels(page, title, [work], false);
  await page.reload();
  await expect(note(page, title).getByText(work, { exact: true })).toHaveCount(0);
  await navigate(page, work);
  await expect(note(page, title)).toBeHidden();
  await expectNote(page, control, 'Keep membership');
});

test('REQ-2.8: Create a note with Reminders', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Call dentist created');
  await createNote(page, title, 'Arrange the appointment', { labels: ['Reminders'] });
  await expect(note(page, title).getByText('Reminders', { exact: true })).toBeVisible();
  await navigate(page, 'Reminders');
  await expectNote(page, title, 'Arrange the appointment');
});
```

## REQ-2.9.spec.ts

Source : `tests/REQ-2.9.spec.ts`

```typescript
// requirement: REQ-2.9
import { test, expect, action, note, section, openHome, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-2.9: Pin an existing note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Meeting agenda 2.8.1');
  await createNote(page, title, 'Discuss the launch');
  await note(page, title).hover();
  await action(note(page, title), `Pin ${title}`).click();
  await page.reload();
  await expectNote(page, title, 'Discuss the launch');
  await expect(section(page, 'Pinned notes').getByRole('region', { name: title, exact: true })).toHaveCount(1);
  await expect(section(page, 'Other notes').getByRole('region', { name: title, exact: true })).toHaveCount(0);
  await note(page, title).hover();
  await expect(action(note(page, title), `Unpin ${title}`)).toHaveAttribute('aria-pressed', 'true');
});

test('REQ-2.9: Unpin an existing note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Meeting agenda 2.8.2');
  await createNote(page, title, 'Keep meeting content', { pinned: true });
  await note(page, title).hover();
  await action(note(page, title), `Unpin ${title}`).click();
  await page.reload();
  await expectNote(page, title, 'Keep meeting content');
  await expect(section(page, 'Pinned notes').getByRole('region', { name: title, exact: true })).toHaveCount(0);
  await expect(section(page, 'Other notes').getByRole('region', { name: title, exact: true })).toHaveCount(1);
  await note(page, title).hover();
  await expect(action(note(page, title), `Pin ${title}`)).toHaveAttribute('aria-pressed', 'false');
});

test('REQ-2.9: Create a pinned note', async ({ page }, info) => {
  await openHome(page);
  const title = identity(info, 'Pinned at creation');
  await createNote(page, title, 'Pinned creation content', { pinned: true });
  await page.reload();
  await expectNote(page, title, 'Pinned creation content');
  await expect(section(page, 'Pinned notes').getByRole('region', { name: title, exact: true })).toHaveCount(1);
  await expect(section(page, 'Other notes').getByRole('region', { name: title, exact: true })).toHaveCount(0);
  await note(page, title).hover();
  await expect(action(note(page, title), `Unpin ${title}`)).toHaveAttribute('aria-pressed', 'true');
});
```

## REQ-3.1.spec.ts

Source : `tests/REQ-3.1.spec.ts`

```typescript
// requirement: REQ-3.1
import { test, expect, action, openHome, createLabel, labelManager } from './helpers';
import { identity } from './fixtures/data';

test('REQ-3.1: Create a user label', async ({ page }, info) => {
  await openHome(page);
  const label = identity(info, 'New user label');
  await createLabel(page, label);
  await page.reload();
  const sidebar = page.getByRole('navigation', { name: 'Sidebar', exact: true });
  await expect(action(sidebar, label)).toHaveCount(1);
  await expect(action(sidebar, label)).toBeVisible();
  const dialog = await labelManager(page);
  const field = dialog.getByRole('textbox', { name: `Label name ${label}`, exact: true });
  await expect(field).toHaveCount(1);
  await expect(field).toHaveValue(label);
  await action(dialog, 'Done').click();
});
```

## REQ-3.2.spec.ts

Source : `tests/REQ-3.2.spec.ts`

```typescript
// requirement: REQ-3.2
import { test, expect, action, note, openHome, navigate, createNote, createLabel, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-3.2: Filter by a user label', async ({ page }, info) => {
  await openHome(page);
  const work = identity(info, 'Work');
  const matching = identity(info, 'Design review');
  const other = identity(info, 'Movie list');
  await createLabel(page, work);
  await createNote(page, matching, 'Work design decisions', { labels: [work] });
  await createNote(page, other, 'An unlabeled movie note');
  await navigate(page, work);
  await expectNote(page, matching, 'Work design decisions');
  await expect(note(page, other)).toBeHidden();
  await expect(action(page.getByRole('navigation', { name: 'Sidebar', exact: true }), work)).toHaveAttribute('aria-current', 'true');
});

test('REQ-3.2: Return to the complete notes list', async ({ page }, info) => {
  await openHome(page);
  const work = identity(info, 'Work');
  const matching = identity(info, 'Design review');
  const other = identity(info, 'Movie list');
  await createLabel(page, work);
  await createNote(page, matching, 'Design details', { labels: [work] });
  await createNote(page, other, 'Movie details');
  await navigate(page, work);
  await expect(note(page, other)).toBeHidden();
  await navigate(page, 'Notes');
  await expectNote(page, matching, 'Design details');
  await expectNote(page, other, 'Movie details');
  await expect(action(page.getByRole('navigation', { name: 'Sidebar', exact: true }), 'Notes')).toHaveAttribute('aria-current', 'true');
});

test('REQ-3.2: Filter by the default Reminders label', async ({ page }, info) => {
  await openHome(page);
  const matching = identity(info, 'Call dentist existing');
  const other = identity(info, 'Movie list');
  await createNote(page, matching, 'Dentist details', { labels: ['Reminders'] });
  await createNote(page, other, 'Movie details');
  await navigate(page, 'Reminders');
  await expectNote(page, matching, 'Dentist details');
  await expect(note(page, other)).toBeHidden();
  await expect(action(page.getByRole('navigation', { name: 'Sidebar', exact: true }), 'Reminders')).toHaveAttribute('aria-current', 'true');
});
```

## REQ-3.3.spec.ts

Source : `tests/REQ-3.3.spec.ts`

```typescript
// requirement: REQ-3.3
import { test, expect, action, note, openHome, navigate, createNote, createLabel, labelManager, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-3.3: Rename a label and retain membership', async ({ page }, info) => {
  await openHome(page);
  const original = identity(info, 'Work editable');
  const renamed = identity(info, 'Work renamed');
  const title = identity(info, 'Label rename control');
  await createLabel(page, original);
  await createNote(page, title, 'Retain label membership', { labels: [original] });
  const dialog = await labelManager(page);
  await dialog.getByRole('textbox', { name: `Label name ${original}`, exact: true }).fill(renamed);
  await action(dialog, `Save label ${original}`).click();
  await action(dialog, 'Done').click();
  await page.reload();
  const sidebar = page.getByRole('navigation', { name: 'Sidebar', exact: true });
  await expect(action(sidebar, original)).toHaveCount(0);
  await expect(action(sidebar, renamed)).toHaveCount(1);
  await expect(note(page, title).getByText(original, { exact: true })).toHaveCount(0);
  await expect(note(page, title).getByText(renamed, { exact: true })).toBeVisible();
  await navigate(page, renamed);
  await expectNote(page, title, 'Retain label membership');
});

test('REQ-3.3: Delete a label without deleting its note', async ({ page }, info) => {
  await openHome(page);
  const label = identity(info, 'Disposable label');
  const title = identity(info, 'Label delete control');
  await createLabel(page, label);
  await createNote(page, title, 'Keep this labeled note', { labels: [label] });
  const dialog = await labelManager(page);
  await action(dialog, `Delete label ${label}`).click();
  await action(dialog, 'Done').click();
  await page.reload();
  await expect(action(page.getByRole('navigation', { name: 'Sidebar', exact: true }), label)).toHaveCount(0);
  await expectNote(page, title, 'Keep this labeled note');
  await expect(note(page, title).getByText(label, { exact: true })).toHaveCount(0);
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
// requirement: REQ-4.1
import { test, expect, action, note, section, openHome, navigate, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-4.1: Search title and content with highlights', async ({ page }, info) => {
  await openHome(page);
  const titleMatch = identity(info, 'Study schedule');
  const contentMatch = identity(info, 'Reading plan');
  const other = identity(info, 'Ocean memo');
  await createNote(page, titleMatch, 'Math on Monday');
  await createNote(page, contentMatch, 'Read a story');
  await createNote(page, other, 'Calm blue waves');
  const search = page.getByRole('searchbox', { name: 'Search', exact: true });
  await search.fill('st');
  await expect(note(page, titleMatch)).toHaveCount(1);
  await expect(note(page, contentMatch)).toHaveCount(1);
  await expect(note(page, other)).toBeHidden();
  // Named highlight regions provide the portable semantic highlight contract.
  for (const title of [titleMatch, contentMatch]) {
    const fragment = note(page, title).getByRole('region', { name: 'Highlight st', exact: true });
    await expect(fragment).toBeVisible();
    await expect(fragment).toHaveText(/^st$/i);
  }
  await search.fill('');
  await navigate(page, 'Notes');
  await expectNote(page, titleMatch, 'Math on Monday');
  await expectNote(page, contentMatch, 'Read a story');
  await expectNote(page, other, 'Calm blue waves');
});

test('REQ-4.1: Choose a suggested label filter', async ({ page }, info) => {
  await openHome(page);
  const matching = identity(info, 'Call dentist existing');
  const other = identity(info, 'Movie list');
  await createNote(page, matching, 'Reminder content', { labels: ['Reminders'] });
  await createNote(page, other, 'Unlabeled content');
  const search = page.getByRole('searchbox', { name: 'Search', exact: true });
  await search.click();
  await expect(section(page, 'Suggested filters')).toBeVisible();
  await action(section(page, 'Suggested filters'), 'Reminders').click();
  await expectNote(page, matching, 'Reminder content');
  await expect(note(page, other)).toBeHidden();
  await search.fill('');
  await navigate(page, 'Notes');
  await expectNote(page, matching, 'Reminder content');
  await expectNote(page, other, 'Unlabeled content');
});
```

## REQ-5.1.spec.ts

Source : `tests/REQ-5.1.spec.ts`

```typescript
// requirement: REQ-5.1
import { test, expect, action, openHome, settingsDialog } from './helpers';

test('REQ-5.1: Save settings and discard canceled changes', async ({ page }) => {
  await openHome(page);
  let dialog = await settingsDialog(page);
  await expect(dialog.getByRole('checkbox', { name: 'Move checked items to bottom', exact: true })).toBeVisible();
  await expect(action(dialog, 'Save')).toBeVisible();
  await expect(action(dialog, 'Cancel')).toBeVisible();
  const option = () => dialog.getByRole('checkbox', { name: 'Add new items to the bottom', exact: true });
  const saved = !(await option().isChecked());
  await option().setChecked(saved);
  await action(dialog, 'Save').click();
  await expect(dialog).toBeHidden();
  await page.reload();
  dialog = await settingsDialog(page);
  await expect(option()).toBeChecked({ checked: saved });
  await option().setChecked(!saved);
  await action(dialog, 'Cancel').click();
  await expect(dialog).toBeHidden();
  dialog = await settingsDialog(page);
  await expect(option()).toBeChecked({ checked: saved });
  await action(dialog, 'Cancel').click();
});
```

## REQ-5.2.spec.ts

Source : `tests/REQ-5.2.spec.ts`

```typescript
// requirement: REQ-5.2
import { test, expect, action, note, section, bounds, openHome, createNote, expectNote } from './helpers';
import { identity } from './fixtures/data';

test('REQ-5.2: Switch grid to list and back', async ({ page }, info) => {
  await openHome(page);
  await expect(action(page, 'List view')).toBeVisible();
  await expect(section(page, 'Notes')).toHaveAccessibleDescription(/Grid view/i);
  const titles = ['View alpha', 'View beta', 'View gamma'].map(example => identity(info, example));
  for (const title of titles) await createNote(page, title, 'Layout content');
  await action(page, 'List view').click();
  await expect(action(page, 'Grid view')).toBeVisible();
  await expect(section(page, 'Notes')).toHaveAccessibleDescription(/List view/i);
  // Responsive geometry is observed without prescribing a DOM or exact widths.
  await expect(async () => {
    const boxes = [];
    for (const title of titles) boxes.push(await bounds(note(page, title)));
    expect(Math.max(...boxes.map(b => b.x)) - Math.min(...boxes.map(b => b.x))).toBeLessThan(3);
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      expect(boxes[i].y + boxes[i].height <= boxes[j].y + 3 || boxes[j].y + boxes[j].height <= boxes[i].y + 3).toBe(true);
    }
  }).toPass({ timeout: 10_000 });
  for (const title of titles) await expectNote(page, title, 'Layout content');
  await action(page, 'Grid view').click();
  await expect(action(page, 'List view')).toBeVisible();
  await expect(section(page, 'Notes')).toHaveAccessibleDescription(/Grid view/i);
  for (const title of titles) await expectNote(page, title, 'Layout content');
});
```
