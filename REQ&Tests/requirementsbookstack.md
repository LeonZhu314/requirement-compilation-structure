# bookstack — spécifications REQ

Fichiers sources regroupés : 24.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
// requirement: REQ-1.1
import { test, expect } from '@playwright/test';
import { enter } from './helpers';

test("REQ-1.1: Show logged-out navigation", async ({ page }) => {
  await enter(page);
  for (const name of ['Login', 'Shelves', 'Books']) await expect(page.getByRole('link', { name, exact: true })).toBeVisible();
});
```

## REQ-1.2.spec.ts

Source : `tests/REQ-1.2.spec.ts`

```typescript
// requirement: REQ-1.2
import { test, expect } from '@playwright/test';
import { enter, region, go, home } from './helpers';

test("REQ-1.2: Return from shelves", async ({ page }) => {
  await enter(page);
  await go(page, 'Shelves');
  await expect(region(page, 'Shelf list')).toBeVisible();
  await home(page);
  await expect(page.getByRole('link', { name: 'Books', exact: true })).toBeVisible();
});
```

## REQ-2.1.spec.ts

Source : `tests/REQ-2.1.spec.ts`

```typescript
// requirement: REQ-2.1
import { test, expect } from '@playwright/test';
import { identity, enter, button, go, login } from './helpers';

test("REQ-2.1: Show login form", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await go(page, 'Login');
  await expect(page.getByLabel('Email', { exact: true })).toBeVisible();
  await expect(page.getByLabel('Password', { exact: true })).toBeVisible();
  await expect(button(page, 'Login')).toBeVisible();
  await expect(page.getByRole('checkbox', { name: 'Remember Me', exact: true })).not.toBeChecked();
});
```

## REQ-2.2.spec.ts

Source : `tests/REQ-2.2.spec.ts`

```typescript
// requirement: REQ-2.2
import { test, expect } from '@playwright/test';
import { ACCOUNT, identity, enter, login } from './helpers';

test("REQ-2.2: Log in with remember me", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page, true);
  await expect(page.getByText(ACCOUNT.nickname, { exact: true })).toBeVisible();
});
```

## REQ-3.1.spec.ts

Source : `tests/REQ-3.1.spec.ts`

```typescript
// requirement: REQ-3.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, login } from './helpers';

test("REQ-3.1: Show personal dashboard regions", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page, true);
  for (const name of ['My Recent Drafts', 'My Recently Viewed', 'My Most Viewed Favorites', 'Recently Updated Pages']) await expect(region(page, name)).toBeVisible();
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
// requirement: REQ-4.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, go, createShelf } from './helpers';

test("REQ-4.1: Show a uniquely identified item", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createShelf(page, id, 'Shelf 4.1');
  await go(page, 'Shelves');
  await expect(entry(region(page, 'Shelf list'), name)).toHaveCount(1);
});
```

## REQ-4.2.spec.ts

Source : `tests/REQ-4.2.spec.ts`

```typescript
// requirement: REQ-4.2
import { test } from '@playwright/test';
import { text, identity, enter, heading, createShelf, openShelf } from './helpers';

test("REQ-4.2: Open from global list", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createShelf(page, id, 'Shelf 4.2.1');
  await openShelf(page, name);
  await heading(page, name);
  await text(page, 'Reference shelf description.');
});
```

## REQ-4.3.spec.ts

Source : `tests/REQ-4.3.spec.ts`

```typescript
// requirement: REQ-4.3
import { test, expect } from '@playwright/test';
import { expectMetadata, identity, named, enter, region, entry, button, heading, metadata, beginShelf, createShelf } from './helpers';

test("REQ-4.3: Save a new shelf", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createShelf(page, id, 'Shelf Created 4.3.1', 'Shelf created by corresponding prerequisite behavior.', 'created, shelf');
  await expect(entry(region(page, 'Shelf list'), name)).toHaveCount(1);
  await entry(region(page, 'Shelf list'), name).click();
  await page.reload();
  await button(page, 'Edit').click();
});

test("REQ-4.3: Cancel new shelf", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await beginShelf(page);
  const name = named(id, 'Shelf Cancelled 4.3.2');
  await metadata(page, name, 'Unsaved shelf description 4.3.2.', 'cancelled, shelf');
  await button(page, 'Cancel').click();
  await heading(page, 'Shelves');
  await expect(entry(region(page, 'Shelf list'), name)).toHaveCount(0);
});
```

## REQ-4.4.spec.ts

Source : `tests/REQ-4.4.spec.ts`

```typescript
// requirement: REQ-4.4
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, heading, text, go, createShelf, openShelf } from './helpers';

test("REQ-4.4: Confirm deletion", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createShelf(page, id, 'Shelf 4.4.1', 'Reference shelf description.');
  await openShelf(page, name);
  await button(page, 'Delete').click();
  await button(page, 'Confirm Delete').click();
  await heading(page, 'Shelves');
  await page.reload();
  await go(page, 'Shelves');
  await expect(entry(region(page, 'Shelf list'), name)).toHaveCount(0);
});

test("REQ-4.4: Cancel deletion", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createShelf(page, id, 'Shelf 4.4.2', 'Reference shelf description.');
  await openShelf(page, name);
  await button(page, 'Delete').click();
  await button(page, 'Cancel').click();
  await heading(page, name);
  await text(page, 'Reference shelf description.');
});
```

## REQ-4.5.spec.ts

Source : `tests/REQ-4.5.spec.ts`

```typescript
// requirement: REQ-4.5
import { test, expect } from '@playwright/test';
import { expectMetadata, identity, named, enter, button, heading, text, metadata, createShelf, openShelf } from './helpers';

test("REQ-4.5: Save metadata changes", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const original = await createShelf(page, id, 'Shelf 4.5.1', 'Reference shelf description.', 'knowledge-base, docs');
  await openShelf(page, original);
  await button(page, 'Edit').click();
  const updated = named(id, 'Shelf Updated 4.5.1');
  await metadata(page, updated, 'Shelf updated by corresponding prerequisite behavior.', 'knowledge-base, docs');
  await button(page, 'Save Shelf').click();
  await heading(page, updated);
  await text(page, 'Shelf updated by corresponding prerequisite behavior.');
  await page.reload();
  await heading(page, updated);
  await text(page, 'Shelf updated by corresponding prerequisite behavior.');
  await button(page, 'Edit').click();
});

test("REQ-4.5: Cancel metadata changes", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const original = await createShelf(page, id, 'Shelf 4.5.2', 'Reference shelf description.', 'knowledge-base, docs');
  await openShelf(page, original);
  await button(page, 'Edit').click();
  const updated = named(id, 'Shelf Updated 4.5.2');
  await metadata(page, updated, 'Shelf updated by corresponding prerequisite behavior.', 'knowledge-base, docs');
  await button(page, 'Cancel').click();
  await heading(page, original);
  await text(page, 'Reference shelf description.');
  await expect(page.getByRole('heading', { name: updated, exact: true })).toHaveCount(0);
});
```

## REQ-5.1.spec.ts

Source : `tests/REQ-5.1.spec.ts`

```typescript
// requirement: REQ-5.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, go, createBook } from './helpers';

test("REQ-5.1: Show a uniquely identified item", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createBook(page, id, 'Book 5.1');
  await go(page, 'Books');
  await expect(entry(region(page, 'Book list'), name)).toHaveCount(1);
});
```

## REQ-5.2.spec.ts

Source : `tests/REQ-5.2.spec.ts`

```typescript
// requirement: REQ-5.2
import { test } from '@playwright/test';
import { text, identity, enter, region, entry, heading, createShelf, createBook, openBook, createShelfBook } from './helpers';

test("REQ-5.2: Open from global list", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createBook(page, id, 'Book 5.2.1');
  await openBook(page, name);
  await heading(page, name);
  await text(page, 'Reference book description.');
});

test("REQ-5.2: Open from containing shelf", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const shelf = await createShelf(page, id, 'Shelf 5.2.2');
  const book = await createShelfBook(page, id, shelf, 'Book 5.2.2');
  await entry(page, shelf).click();
  await entry(region(page, 'Book list'), book).click();
  await heading(page, book);
  await text(page, 'Book created by corresponding prerequisite behavior.');
});
```

## REQ-5.3.spec.ts

Source : `tests/REQ-5.3.spec.ts`

```typescript
// requirement: REQ-5.3
import { test, expect } from '@playwright/test';
import { expectMetadata, identity, named, enter, region, entry, button, heading, text, metadata, beginBook, createBook } from './helpers';

test("REQ-5.3: Save a new book", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createBook(page, id, 'Book Created 5.3.1', 'Book created by corresponding prerequisite behavior.', 'created, book');
  await heading(page, name);
  await text(page, 'Book created by corresponding prerequisite behavior.');
  await page.reload();
  await button(page, 'Edit').click();
});

test("REQ-5.3: Cancel new book", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await beginBook(page);
  const name = named(id, 'Book Cancelled 5.3.2');
  await metadata(page, name, 'Unsaved book description 5.3.2.', 'cancelled, book');
  await button(page, 'Cancel').click();
  await heading(page, 'Books');
  await expect(entry(region(page, 'Book list'), name)).toHaveCount(0);
});
```

## REQ-5.4.spec.ts

Source : `tests/REQ-5.4.spec.ts`

```typescript
// requirement: REQ-5.4
import { test, expect } from '@playwright/test';
import { expectMetadata, identity, named, enter, button, heading, text, metadata, createBook, openBook } from './helpers';

test("REQ-5.4: Save metadata changes", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const original = await createBook(page, id, 'Book 5.4.1', 'Reference book description.', 'manual, handbook');
  await openBook(page, original);
  await button(page, 'Edit').click();
  const updated = named(id, 'Book Updated 5.4.1');
  await metadata(page, updated, 'Book updated by corresponding prerequisite behavior.', 'manual, handbook');
  await button(page, 'Save Book').click();
  await heading(page, updated);
  await text(page, 'Book updated by corresponding prerequisite behavior.');
  await page.reload();
  await heading(page, updated);
  await text(page, 'Book updated by corresponding prerequisite behavior.');
  await button(page, 'Edit').click();
});

test("REQ-5.4: Cancel metadata changes", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const original = await createBook(page, id, 'Book 5.4.2', 'Reference book description.', 'manual, handbook');
  await openBook(page, original);
  await button(page, 'Edit').click();
  const updated = named(id, 'Book Updated 5.4.2');
  await metadata(page, updated, 'Book updated by corresponding prerequisite behavior.', 'manual, handbook');
  await button(page, 'Cancel').click();
  await heading(page, original);
  await text(page, 'Reference book description.');
  await expect(page.getByRole('heading', { name: updated, exact: true })).toHaveCount(0);
});
```

## REQ-5.5.spec.ts

Source : `tests/REQ-5.5.spec.ts`

```typescript
// requirement: REQ-5.5
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, heading, text, go, createBook, openBook } from './helpers';

test("REQ-5.5: Confirm deletion", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createBook(page, id, 'Book 5.5.1', 'Reference book description.');
  await openBook(page, name);
  await button(page, 'Delete').click();
  await button(page, 'Confirm Delete').click();
  await heading(page, 'Books');
  await page.reload();
  await go(page, 'Books');
  await expect(entry(region(page, 'Book list'), name)).toHaveCount(0);
});

test("REQ-5.5: Cancel deletion", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const name = await createBook(page, id, 'Book 5.5.2', 'Reference book description.');
  await openBook(page, name);
  await button(page, 'Delete').click();
  await button(page, 'Cancel').click();
  await heading(page, name);
  await text(page, 'Reference book description.');
});
```

## REQ-5.6.spec.ts

Source : `tests/REQ-5.6.spec.ts`

```typescript
// requirement: REQ-5.6
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, heading, createShelf, createShelfBook } from './helpers';

test("REQ-5.6: Save a book with shelf association", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const shelf = await createShelf(page, id, 'Shelf 5.6.1');
  const book = await createShelfBook(page, id, shelf, 'Book Created 5.6.1');
  await heading(page, book);
  await entry(page, shelf).click();
  await heading(page, shelf);
  await expect(entry(region(page, 'Book list'), book)).toBeVisible();
});
```

## REQ-6.1.spec.ts

Source : `tests/REQ-6.1.spec.ts`

```typescript
// requirement: REQ-6.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, home, login, heading, createBook, createPage } from './helpers';

test("REQ-6.1: Publish a page", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const book = await createBook(page, id, 'Book 6.1.1');
  const name = await createPage(page, id, book, 'Page Created 6.1.1', 'Page content created by corresponding prerequisite behavior.');
  await heading(page, book);
  await expect(entry(region(page, 'Page list'), name)).toHaveCount(1);
});

test("REQ-6.1: Save an owned recent draft", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const book = await createBook(page, id, 'Book 6.1.2');
  const draft = await createPage(page, id, book, 'Page Draft 6.1.2', 'Draft content created by corresponding prerequisite behavior.', true);
  await home(page);
  await expect(entry(region(page, 'My Recent Drafts'), draft)).toHaveCount(1);
});
```

## REQ-6.2.spec.ts

Source : `tests/REQ-6.2.spec.ts`

```typescript
// requirement: REQ-6.2
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, login, heading, createBook, openBook, createPage } from './helpers';

test("REQ-6.2: Confirm draft deletion", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const book = await createBook(page, id, 'Book 6.1.3');
  const draft = await createPage(page, id, book, 'Draft 6.1.3', 'Disposable draft.', true);
  await openBook(page, book);
  await entry(region(page, 'Page list'), draft).click();
  await button(page, 'Delete Draft').click();
  await button(page, 'Confirm Delete').click();
  await heading(page, book);
  await expect(entry(region(page, 'Page list'), draft)).toHaveCount(0);
});
```

## REQ-6.3.spec.ts

Source : `tests/REQ-6.3.spec.ts`

```typescript
// requirement: REQ-6.3
import { test, expect } from '@playwright/test';
import { identity, named, enter, region, entry, button, heading, text, createBook } from './helpers';

test("REQ-6.3: Save and open a chapter", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const book = await createBook(page, id, 'Book 6.2.1');
  await button(page, 'New Chapter').click();
  const chapter = named(id, 'Chapter Created 6.2.1');
  await page.getByLabel('Name', { exact: true }).fill(chapter);
  await page.getByLabel('Description', { exact: true }).fill('Chapter created by corresponding prerequisite behavior.');
  await button(page, 'Save Chapter').click();
  await expect(entry(region(page, 'Chapter list'), chapter)).toHaveCount(1);
  await entry(region(page, 'Chapter list'), chapter).click();
  await heading(page, chapter);
  await text(page, 'Chapter created by corresponding prerequisite behavior.');
});
```

## REQ-6.4.spec.ts

Source : `tests/REQ-6.4.spec.ts`

```typescript
// requirement: REQ-6.4
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, heading, text, createBook, createPage } from './helpers';

test("REQ-6.4: Read selected page", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const book = await createBook(page, id, 'Book 6.3.1');
  const name = await createPage(page, id, book, 'Page 6.3.1', 'Reading content for Page 6.3.1.');
  await entry(region(page, 'Page list'), name).click();
  await heading(page, name);
  await text(page, 'Reading content for Page 6.3.1.');
});

test("REQ-6.4: Reopen page editor", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const book = await createBook(page, id, 'Book 6.3.2');
  const name = await createPage(page, id, book, 'Page 6.3.2', 'Reading content for Page 6.3.2.');
  await entry(region(page, 'Page list'), name).click();
  await button(page, 'Edit').click();
  await expect(page.getByPlaceholder('Page title', { exact: true })).toHaveValue(name);
  await expect(page.getByPlaceholder('Write your page content here...', { exact: true })).toHaveValue('Reading content for Page 6.3.2.');
  await expect(button(page, 'Save Page')).toBeVisible();
});
```

## REQ-7.1.spec.ts

Source : `tests/REQ-7.1.spec.ts`

```typescript
// requirement: REQ-7.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, home, login, heading, createShelf, openShelf } from './helpers';

test("REQ-7.1: Record shelf visit", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const shelf = await createShelf(page, id, 'Shelf 7.1');
  await openShelf(page, shelf);
  await home(page);
  const collection = region(page, 'My Recently Viewed');
  await expect(entry(region(page, 'My Recently Viewed'), shelf)).toHaveCount(1);
});

test("REQ-7.1: Reopen visited shelf", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const shelf = await createShelf(page, id, 'Shelf 7.2');
  await openShelf(page, shelf);
  await home(page);
  const collection = region(page, 'My Recently Viewed');
  await expect(entry(region(page, 'My Recently Viewed'), shelf)).toHaveCount(1);
  await entry(region(page, 'My Recently Viewed'), shelf).click();
  await heading(page, shelf);
});
```

## REQ-8.1.spec.ts

Source : `tests/REQ-8.1.spec.ts`

```typescript
// requirement: REQ-8.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, home, login, createBook } from './helpers';

test("REQ-8.1: Favorite a book", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  await createBook(page, id, 'Book 8.1');
  await expect(button(page, 'Favorite')).toHaveAttribute('aria-pressed', 'false');
  await button(page, 'Favorite').click();
  await expect(button(page, 'Unfavorite')).toHaveAttribute('aria-pressed', 'true');
});

test("REQ-8.1: Persist removal of a favorite", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const book = await createBook(page, id, 'Book Unfavorite');
  await button(page, 'Favorite').click();
  await expect(button(page, 'Unfavorite')).toHaveAttribute('aria-pressed', 'true');
  await page.reload();
  await expect(button(page, 'Unfavorite')).toHaveAttribute('aria-pressed', 'true');
  await button(page, 'Unfavorite').click();
  await expect(button(page, 'Favorite')).toHaveAttribute('aria-pressed', 'false');
  await page.reload();
  await expect(button(page, 'Favorite')).toHaveAttribute('aria-pressed', 'false');
  await home(page);
  await expect(entry(region(page, 'My Most Viewed Favorites'), book)).toHaveCount(0);
});
```

## REQ-8.2.spec.ts

Source : `tests/REQ-8.2.spec.ts`

```typescript
// requirement: REQ-8.2
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, button, home, login, heading, createBook } from './helpers';

test("REQ-8.2: Open favorited book", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  await login(page);
  const book = await createBook(page, id, 'Book 8.2');
  await button(page, 'Favorite').click();
  await expect(button(page, 'Unfavorite')).toHaveAttribute('aria-pressed', 'true');
  await home(page);
  const collection = region(page, 'My Most Viewed Favorites');
  await entry(region(page, 'My Most Viewed Favorites'), book).click();
  await heading(page, book);
});
```

## REQ-9.1.spec.ts

Source : `tests/REQ-9.1.spec.ts`

```typescript
// requirement: REQ-9.1
import { test, expect } from '@playwright/test';
import { identity, enter, region, entry, home, heading, text, createBook, createPage } from './helpers';

test("REQ-9.1: Open recently published page", async ({ page }, testInfo) => {
  const id = identity(testInfo);
  await enter(page);
  const book = await createBook(page, id, 'Book 9.1');
  const name = await createPage(page, id, book, 'Page Updated 9.1', 'Page content created by corresponding prerequisite behavior.');
  await home(page);
  const collection = region(page, 'Recently Updated Pages');
  await entry(region(page, 'Recently Updated Pages'), name).click();
  await heading(page, name);
  await text(page, 'Page content created by corresponding prerequisite behavior.');
});
```
