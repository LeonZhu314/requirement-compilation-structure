# 12306 — spécifications REQ

Fichiers sources regroupés : 93.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
// requirement: REQ-1.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, search } from './helpers';
test("REQ-1.1: Browse public homepage", async ({ page }) => {
    await entry(page);
    await expect(page.getByRole('img', { name: '12306 logo', exact: true })).toBeVisible();
    for (const name of ['Login', 'Register', 'My 12306'])
        await expect(link(page, name)).toBeVisible();
    for (const name of ['Home', 'Booking', 'Travel guide'])
        await expect(link(page.getByRole('navigation'), name)).toBeVisible();
    const banners = region(page, 'Home banners');
    await expect(banners.getByRole('img', { name: 'Banner 1', exact: true })).toBeVisible();
    await button(banners, 'Next banner').click();
    await expect(banners.getByRole('img', { name: 'Banner 2', exact: true })).toBeVisible();
    await button(banners, 'Next banner').click();
    await expect(banners.getByRole('img', { name: 'Banner 3', exact: true })).toBeVisible();
    const s = region(page, 'Ticket search');
    await expect(s.getByPlaceholder('From', { exact: true })).toHaveCount(1);
    await expect(s.getByPlaceholder('To', { exact: true })).toHaveCount(1);
    await expect(field(s, 'Date')).toHaveCount(1);
    await expect(button(s, 'Search')).toBeEnabled();
    await expect(region(page, 'Quick Guide')).toBeVisible();
    for (const name of ['How to book tickets online?', 'More'])
        await expect(link(region(page, 'Quick Guide'), name)).toBeVisible();
});
```

## REQ-2.1.1.spec.ts

Source : `tests/REQ-2.1.1.spec.ts`

```typescript
// requirement: REQ-2.1.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-2.1.1: Open traveler registration", async ({ page }) => {
  await entry(page);
  await link(page, 'Register').click();
  for (const name of ['Nationality', 'Name', 'Passport number', 'Password', 'Confirm Password']) await expect(field(page, name)).toBeVisible();
  await expect(button(page, 'Register')).toBeVisible();
});
```

## REQ-2.1.2.spec.ts

Source : `tests/REQ-2.1.2.spec.ts`

```typescript
// requirement: REQ-2.1.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, register, login, home } from './helpers';
test("REQ-2.1.2: Create durable account", async ({ page }) => {
    await entry(page);
    await register(page);
    await text(page, 'Registration successful.');
    await home(page);
    if (await link(page, 'Sign Out').isVisible())
        await link(page, 'Sign Out').click();
    await page.reload();
    await login(page, 'traveler_new');
    await page.reload();
    await expect(link(page, 'Sign Out')).toBeVisible();
});
```

## REQ-2.1.3.spec.ts

Source : `tests/REQ-2.1.3.spec.ts`

```typescript
// requirement: REQ-2.1.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, text, register, home, confirmation } from './helpers';
test("REQ-2.1.3: Reject missing fields", async ({ page }) => {
    await entry(page);
    await link(page, 'Register').click();
    await button(page, 'Register').click();
    await text(page, 'Please fill in all required fields.');
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Reject duplicate passport", async ({ page }) => {
    await entry(page);
    await register(page, { passport: 'P20260002', username: 'existing_passport' });
    await home(page);
    if (await link(page, 'Sign Out').isVisible())
        await link(page, 'Sign Out').click();
    await register(page, { "passport": "P20260002", "username": "duplicate_passport_user" });
    await text(page, "Passport number already exists.");
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Reject duplicate username", async ({ page }) => {
    await entry(page);
    await register(page, { passport: 'P20260104', username: 'username_taken' });
    await home(page);
    if (await link(page, 'Sign Out').isVisible())
        await link(page, 'Sign Out').click();
    await register(page, { "passport": "P20260004", "username": "username_taken" });
    await text(page, "Username already exists.");
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Reject password mismatch", async ({ page }) => {
    await entry(page);
    await register(page, { "passport": "P20260007", "username": "traveler_mismatch", "confirm": "Password123!Mismatch" });
    await text(page, "Passwords do not match.");
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Reject invalid email", async ({ page }) => {
    await entry(page);
    await register(page, { "passport": "P20260008", "username": "traveler_invalid_email", "email": "invalid-email" });
    await text(page, "Invalid email address format.");
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Require agreement acceptance", async ({ page }) => {
    await entry(page);
    await register(page, { "passport": "P20260009", "username": "traveler_agreement", "agree": false });
    await text(page, "Please agree to the Terms of Service and Privacy Policy.");
    await expect(field(page, 'Username')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
test("REQ-2.1.3: Reject missing confirmation password", async ({ page }) => {
    await entry(page);
    await register(page, { username: 'traveler_missing_confirm', passport: 'P20260015', confirm: '' });
    await text(page, 'Please fill in all required fields.');
    await expect(field(page, 'Confirm Password')).toBeVisible();
    await expect(page.getByText('Registration successful.', { exact: true })).not.toBeVisible();
});
```

## REQ-2.2.1.spec.ts

Source : `tests/REQ-2.2.1.spec.ts`

```typescript
// requirement: REQ-2.2.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-2.2.1: Open credential login", async ({ page }) => {
  await entry(page);
  await link(page, 'Login').click();
  await expect(page.getByPlaceholder('Email/Username/Mobile number', { exact: true })).toBeVisible();
  await expect(page.getByPlaceholder('Password', { exact: true })).toBeVisible();
  await expect(button(page, 'LOGIN')).toBeVisible();
});
```

## REQ-2.2.2.spec.ts

Source : `tests/REQ-2.2.2.spec.ts`

```typescript
// requirement: REQ-2.2.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, login, home, region } from './helpers';
test("REQ-2.2.2: Authenticate by username email and mobile", async ({ page }) => {
    await entry(page);
    for (const identity of ['registered_user', 'registered_user@example.com', '13800000010']) {
        await login(page, identity);
        await expect.poll(async () => (await page.getByRole('status').filter({ visible: true }).allTextContents())
            .some(message => message.includes('Login successful'))).toBe(true);
        await expect(link(page.getByRole('navigation'), 'Booking')).toBeVisible();
        await home(page);
        await expect(region(page, 'Ticket search')).toBeVisible();
        await expect(link(page, 'My 12306')).toBeVisible();
        await expect(link(page, 'Sign Out')).toBeVisible();
        await page.reload();
        await expect(link(page, 'Sign Out')).toBeVisible();
        await link(page, 'Sign Out').click();
        await expect(link(page, 'Login')).toBeVisible();
        await expect(link(page, 'Sign Out')).not.toBeVisible();
    }
});
test("REQ-2.2.2: Reject empty credentials", async ({ page }) => {
    await entry(page);
    await login(page, "", "", false);
    await text(page, "Please enter your username/email/phone number and password.");
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
test("REQ-2.2.2: Reject unknown account", async ({ page }) => {
    await entry(page);
    await login(page, "unknown_account", "Password123!", false);
    await text(page, "User not found.");
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
test("REQ-2.2.2: Reject wrong password", async ({ page }) => {
    await entry(page);
    await login(page, "registered_user", "WrongPassword123!", false);
    await text(page, "Incorrect password.");
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
test("REQ-2.2.2: Reject missing password", async ({ page }) => {
    await entry(page);
    await login(page, "registered_user", "", false);
    await text(page, 'Please enter your username/email/phone number and password.');
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
test("REQ-2.2.2: Reject missing account", async ({ page }) => {
    await entry(page);
    await login(page, "", "Password123!", false);
    await text(page, 'Please enter your username/email/phone number and password.');
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
```

## REQ-2.2.3.spec.ts

Source : `tests/REQ-2.2.3.spec.ts`

```typescript
// requirement: REQ-2.2.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, login } from './helpers';
test("REQ-2.2.3: Open registration from login", async ({ page }) => {
    await entry(page);
    await link(page, 'Login').click();
    await link(page, 'No account yet? Register now.').click();
    await expect(field(page, 'Nationality')).toBeVisible();
    await expect(field(page, 'Passport number')).toBeVisible();
    await expect(button(page, 'Register')).toBeVisible();
});
```

## REQ-2.3.spec.ts

Source : `tests/REQ-2.3.spec.ts`

```typescript
// requirement: REQ-2.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, login } from './helpers';
test("REQ-2.3: Clear persisted login", async ({ page }) => {
    await entry(page);
    await login(page);
    await link(page, 'Sign Out').click();
    await text(page, 'Logout successful.');
    await page.reload();
    await expect(link(page, 'Login')).toBeVisible();
    await expect(link(page, 'Register')).toBeVisible();
    await expect(link(page, 'Sign Out')).not.toBeVisible();
});
```

## REQ-2.4.spec.ts

Source : `tests/REQ-2.4.spec.ts`

```typescript
// requirement: REQ-2.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, login, home, recover, PASS } from './helpers';
test("REQ-2.4: Reject missing identity", async ({ page }) => {
    await entry(page);
    await recover(page, "", "", false);
    await text(page, "Please enter your email and ID number.");
    await expect(field(page, 'New password:')).not.toBeVisible();
});
test("REQ-2.4: Reject mismatched identity", async ({ page }) => {
    await entry(page);
    await recover(page, "wrong@example.com", "P20260011", false);
    await text(page, "Email address and ID number do not match.");
    await expect(field(page, 'New password:')).not.toBeVisible();
});
test("REQ-2.4: Reject new password mismatch", async ({ page }) => {
    await entry(page);
    await recover(page, 'reset_mismatch_user@example.com', 'P20260012');
    await field(page, 'New password:').fill(PASS + 'X');
    await field(page, 'Confirm new password:').fill(PASS + 'Y');
    await button(page, 'submit').click();
    await text(page, 'Passwords do not match.');
    await expect(field(page, 'New password:')).toBeVisible();
    await home(page);
    await login(page, 'reset_mismatch_user');
});
test("REQ-2.4: Reject missing recovery email", async ({ page }) => {
    await entry(page);
    await recover(page, "", "P20260011", false);
    await text(page, 'Please enter your email and ID number.');
    await expect(field(page, 'New password:')).not.toBeVisible();
    await expect(field(page, 'Email:')).toBeVisible();
});
test("REQ-2.4: Reject missing recovery ID", async ({ page }) => {
    await entry(page);
    await recover(page, "reset_user@example.com", "", false);
    await text(page, 'Please enter your email and ID number.');
    await expect(field(page, 'New password:')).not.toBeVisible();
    await expect(field(page, 'Email:')).toBeVisible();
});
```

## REQ-2.5.1.spec.ts

Source : `tests/REQ-2.5.1.spec.ts`

```typescript
// requirement: REQ-2.5.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { openAgreement, entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-2.5.1: Open registration agreement pages", async ({ page }) => {
  for (const name of ['Terms of Service', 'Privacy Policy']) {
    await entry(page);
    await link(page, 'Register').click();
    await openAgreement(page, name);
    await expect(page.getByRole('heading', { name, exact: true })).toBeVisible();
  }
});
```

## REQ-2.5.2.spec.ts

Source : `tests/REQ-2.5.2.spec.ts`

```typescript
// requirement: REQ-2.5.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { openAgreement, entry, link } from './helpers';
test("REQ-2.5.2: Read Terms of Service", async ({ page }) => {
    await entry(page);
    await link(page, 'Register').click();
    await openAgreement(page, "Terms of Service");
    await expect(page.getByRole('heading', { name: "Terms of Service", exact: true })).toBeVisible();
});
```

## REQ-2.5.3.spec.ts

Source : `tests/REQ-2.5.3.spec.ts`

```typescript
// requirement: REQ-2.5.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { openAgreement, entry, link } from './helpers';
test("REQ-2.5.3: Read Privacy Policy", async ({ page }) => {
    await entry(page);
    await link(page, 'Register').click();
    await openAgreement(page, "Privacy Policy");
    await expect(page.getByRole('heading', { name: "Privacy Policy", exact: true })).toBeVisible();
});
```

## REQ-3.1.1.spec.ts

Source : `tests/REQ-3.1.1.spec.ts`

```typescript
// requirement: REQ-3.1.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-3.1.1: Open public station and date selectors", async ({ page }) => {
  await entry(page);
  await page.getByPlaceholder('From', { exact: true }).click();
  for (const name of ['Popular', 'ABCDE']) await expect(page.getByRole('tab', { name, exact: true })).toBeVisible();
  await home(page);
  await field(page, 'Date').click();
  await expect(button(page, '2026-07-21')).toBeVisible();
  await expect(button(page, 'Search')).toBeVisible();
});
```

## REQ-3.1.2.spec.ts

Source : `tests/REQ-3.1.2.spec.ts`

```typescript
// requirement: REQ-3.1.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button } from './helpers';
test("REQ-3.1.2: Choose Shanghai using pinyin and Chinese", async ({ page }) => {
    await entry(page);
    for (const query of ['shang', '上海']) {
        await page.getByPlaceholder('From', { exact: true }).fill(query);
        await expect(page.getByRole('heading', { name: 'Top destinations', exact: true })).toBeVisible();
        await expect(button(page, 'Shanghai (上海)')).toHaveCount(1);
        await button(page, 'Shanghai (上海)').click();
        await expect(page.getByPlaceholder('From', { exact: true })).toHaveValue('Shanghai');
    }
});
test("REQ-3.1.2: Choose Beijing from alphabetical selector", async ({ page }) => {
    await entry(page);
    await page.getByPlaceholder('From', { exact: true }).click();
    for (const name of ['Popular', 'ABCDE', 'FGHIJ', 'KLMNO', 'PQRST', 'UVWXYZ'])
        await expect(page.getByRole('tab', { name, exact: true })).toBeVisible();
    await page.getByRole('tab', { name: 'ABCDE', exact: true }).click();
    await expect(button(page, 'Beijing (北京)')).toHaveCount(1);
    await button(page, 'Beijing (北京)').click();
    await expect(page.getByPlaceholder('From', { exact: true })).toHaveValue('Beijing');
});
```

## REQ-3.1.3.spec.ts

Source : `tests/REQ-3.1.3.spec.ts`

```typescript
// requirement: REQ-3.1.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, region, search } from './helpers';
test("REQ-3.1.3: Select departure date", async ({ page }) => {
    await entry(page);
    await field(page, 'Date').click();
    await button(page, '2026-07-21').click();
    await expect(field(page, 'Date')).toHaveValue('2026-07-21');
});
test("REQ-3.1.3: Reject past date", async ({ page }) => {
    await entry(page);
    await field(page, 'Date').fill('2026-07-20');
    await button(page, 'Search').click();
    await text(page, 'Please choose a departure date from 2026-07-21 through 2026-08-04.');
    await expect(region(page, 'Ticket search')).toBeVisible();
});
test("REQ-3.1.3: Reject date beyond sale window", async ({ page }) => {
    await entry(page);
    await field(page, 'Date').fill('2026-08-05');
    await button(page, 'Search').click();
    await text(page, 'Please choose a departure date from 2026-07-21 through 2026-08-04.');
    await expect(region(page, 'Ticket search')).toBeVisible();
});
```

## REQ-3.2.spec.ts

Source : `tests/REQ-3.2.spec.ts`

```typescript
// requirement: REQ-3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, field, text, region, search, expectTrainIds, checkHeaders, trains } from './helpers';
test("REQ-3.2: Show matching trains and preserve criteria", async ({ page }) => {
    await entry(page);
    await search(page);
    await expect(page.getByPlaceholder('From', { exact: true })).toHaveValue('Shanghai');
    await expect(page.getByPlaceholder('To', { exact: true })).toHaveValue('Beijing');
    await expect(field(page, 'Date')).toHaveValue('2026-07-21');
    await text(page, 'Shanghai (上海) - Beijing (北京)');
    await text(page, '3 results');
    await expect(region(page, 'Travel dates')).toBeVisible();
    await expect(region(page, 'Filter')).toBeVisible();
    await checkHeaders(page, ['Train No.', 'Departure Time', 'Travel time', 'Arrival Time', 'Price']);
    await expectTrainIds(page, ['G1001', 'G1002', 'K1003']);
});
test("REQ-3.2: Reject empty From", async ({ page }) => {
    await entry(page);
    await search(page, 'Shanghai', 'Beijing', '2026-07-21', "From");
    await text(page, "Please enter a valid departure place.");
    await expect(region(page, 'Ticket search')).toBeVisible();
});
test("REQ-3.2: Reject empty To", async ({ page }) => {
    await entry(page);
    await search(page, 'Shanghai', 'Beijing', '2026-07-21', "To");
    await text(page, "Please enter a valid arrival place.");
    await expect(region(page, 'Ticket search')).toBeVisible();
});
```

## REQ-3.3.1.spec.ts

Source : `tests/REQ-3.3.1.spec.ts`

```typescript
// requirement: REQ-3.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, search } from './helpers';
test("REQ-3.3.1: Show fare with bookable other class", async ({ page }) => {
    await entry(page);
    await search(page);
    const r = row(page, 'G1001');
    await expect(r).toContainText('Second-class seat');
    await expect(r).toContainText('CNY 576');
    await expect(button(r, 'Book')).toBeEnabled();
});
```

## REQ-3.3.2.spec.ts

Source : `tests/REQ-3.3.2.spec.ts`

```typescript
// requirement: REQ-3.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, field, text, search, expectTrainIds, trains } from './helpers';
test("REQ-3.3.2: Show no direct trains", async ({ page }) => {
    await entry(page);
    await search(page, 'Shanghai', 'Lhasa');
    await expect(page.getByPlaceholder('From', { exact: true })).toHaveValue('Shanghai');
    await expect(page.getByPlaceholder('To', { exact: true })).toHaveValue('Lhasa');
    await expect(field(page, 'Date')).toHaveValue('2026-07-21');
    await expect(page.getByRole('img', { name: 'No trains', exact: true })).toBeVisible();
    await text(page, '0 results');
    await text(page, 'sorry, according to your inquiry condition, there is no train at present.');
    await expectTrainIds(page, []);
});
```

## REQ-3.4.1.spec.ts

Source : `tests/REQ-3.4.1.spec.ts`

```typescript
// requirement: REQ-3.4.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, search, expectTrainIds } from './helpers';
test("REQ-3.4.1: Change date using date picker", async ({ page }) => {
    await entry(page);
    await search(page);
    await field(page, 'Date').click();
    await button(page, '2026-07-22').click();
    await button(page, 'Search').click();
    await expect(field(page, 'Date')).toHaveValue('2026-07-22');
    await expectTrainIds(page, ['G1001', 'G1002', 'K1003', 'G2002']);
});
```

## REQ-3.4.2.spec.ts

Source : `tests/REQ-3.4.2.spec.ts`

```typescript
// requirement: REQ-3.4.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, region, search, expectTrainIds } from './helpers';
test("REQ-3.4.2: Change date using Travel dates", async ({ page }) => {
    await entry(page);
    await search(page);
    await button(region(page, 'Travel dates'), '2026-07-22').click();
    await expect(field(page, 'Date')).toHaveValue('2026-07-22');
    await expectTrainIds(page, ['G1001', 'G1002', 'K1003', 'G2002']);
});
```

## REQ-3.5.1.spec.ts

Source : `tests/REQ-3.5.1.spec.ts`

```typescript
// requirement: REQ-3.5.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortTrains } from './helpers';
test("REQ-3.5.1: Toggle Departure Time sorting", async ({ page }) => {
    await entry(page);
    await search(page);
    await sortTrains(page, "Departure Time", "departure");
});
```

## REQ-3.5.2.spec.ts

Source : `tests/REQ-3.5.2.spec.ts`

```typescript
// requirement: REQ-3.5.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortTrains } from './helpers';
test("REQ-3.5.2: Toggle Travel time sorting", async ({ page }) => {
    await entry(page);
    await search(page);
    await sortTrains(page, "Travel time", "duration");
});
```

## REQ-3.5.3.spec.ts

Source : `tests/REQ-3.5.3.spec.ts`

```typescript
// requirement: REQ-3.5.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortTrains } from './helpers';
test("REQ-3.5.3: Toggle Arrival Time sorting", async ({ page }) => {
    await entry(page);
    await search(page);
    await sortTrains(page, "Arrival Time", "arrival");
});
```

## REQ-3.6.1.spec.ts

Source : `tests/REQ-3.6.1.spec.ts`

```typescript
// requirement: REQ-3.6.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, region, search, expectTrainIds } from './helpers';
test("REQ-3.6.1: Restrict train type", async ({ page }) => {
    await entry(page);
    await search(page);
    await region(page, 'Filter').getByRole('group', { name: 'Train type', exact: true }).getByRole('checkbox', { name: 'G/C/D', exact: true }).check();
    await expectTrainIds(page, ["G1001", "G1002"]);
});
test("REQ-3.6.1: Filter Other train types", async ({ page }) => {
    await entry(page);
    await search(page);
    await region(page, 'Filter').getByRole('group', { name: 'Train type', exact: true }).getByRole('checkbox', { name: 'Other', exact: true }).check();
    await expectTrainIds(page, ['K1003']);
});
test("REQ-3.6.1: Restore all train types", async ({ page }) => {
    await entry(page);
    await search(page);
    const group = region(page, 'Filter').getByRole('group', { name: 'Train type', exact: true });
    await group.getByRole('checkbox', { name: 'G/C/D', exact: true }).check();
    await expectTrainIds(page, ['G1001', 'G1002']);
    await group.getByRole('checkbox', { name: 'All', exact: true }).check();
    await expectTrainIds(page, ['G1001', 'G1002', 'K1003']);
});
```

## REQ-3.6.2.spec.ts

Source : `tests/REQ-3.6.2.spec.ts`

```typescript
// requirement: REQ-3.6.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, field, region, search, expectTrainIds } from './helpers';
test("REQ-3.6.2: Filter departure station", async ({ page }) => {
    await entry(page);
    await search(page);
    await field(region(page, 'Filter'), 'From Station').selectOption({ label: 'Shanghai Hongqiao' });
    await expectTrainIds(page, ["G1001"]);
});
```

## REQ-3.6.3.spec.ts

Source : `tests/REQ-3.6.3.spec.ts`

```typescript
// requirement: REQ-3.6.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, field, region, search, expectTrainIds } from './helpers';
test("REQ-3.6.3: Filter arrival station", async ({ page }) => {
    await entry(page);
    await search(page);
    await field(region(page, 'Filter'), 'To Station').selectOption({ label: 'Beijing South' });
    await expectTrainIds(page, ["G1001", "K1003"]);
});
```

## REQ-3.6.4.spec.ts

Source : `tests/REQ-3.6.4.spec.ts`

```typescript
// requirement: REQ-3.6.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, field, region, search, expectTrainIds } from './helpers';
test("REQ-3.6.4: Filter morning departures", async ({ page }) => {
    await entry(page);
    await search(page);
    await field(region(page, 'Filter'), 'Departure time').selectOption({ label: '06:00-12:00' });
    await expectTrainIds(page, ["G1001"]);
});
```

## REQ-3.7.spec.ts

Source : `tests/REQ-3.7.spec.ts`

```typescript
// requirement: REQ-3.7
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, defaultResults } from './helpers';
test("REQ-3.7: Open Tickets quick entry", async ({ page }) => {
    await entry(page);
    await link(page.getByRole('navigation'), 'Booking').hover();
    await link(page, 'Tickets').click();
    await defaultResults(page);
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
// requirement: REQ-4.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, region, search, planIds, expectTrainIds, plans } from './helpers';
test("REQ-4.1: Show feasible plans and segment details", async ({ page }) => {
    await entry(page);
    await search(page, 'Yancheng', 'Lhasa');
    await expectTrainIds(page, []);
    await expect.poll(() => planIds(page)).toEqual(['D2002', 'D2001']);
    const p = region(page, 'Transfer plans').getByRole('article').filter({ hasText: 'D2001' });
    for (const value of ['D2001', 'Yancheng', 'Beijing', '08:00', '12:00', 'CNY 200', 'Z21', 'Lhasa', '13:00', '19:00', 'CNY 400', 'Transfer waiting 1h 0m', 'Total travel time: 2100 minutes'])
        await expect(p).toContainText(value);
    await expect(button(p, 'Book')).toBeEnabled();
    await expect(region(page, 'Transfer plans').getByText('D2003')).not.toBeVisible();
    for (const plan of plans)
        await expect(region(page, 'Transfer plans').getByRole('article').filter({ hasText: plan.first })).toContainText(`Transfer waiting ${Math.floor(plan.wait / 60)}h ${plan.wait % 60}m`);
});
```

## REQ-4.2.1.spec.ts

Source : `tests/REQ-4.2.1.spec.ts`

```typescript
// requirement: REQ-4.2.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortPlans } from './helpers';
test("REQ-4.2.1: Toggle transfer Departure Time", async ({ page }) => {
    await entry(page);
    await search(page, 'Yancheng', 'Lhasa');
    await sortPlans(page, "Departure Time", "departure");
});
```

## REQ-4.2.2.spec.ts

Source : `tests/REQ-4.2.2.spec.ts`

```typescript
// requirement: REQ-4.2.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortPlans } from './helpers';
test("REQ-4.2.2: Toggle transfer Travel time", async ({ page }) => {
    await entry(page);
    await search(page, 'Yancheng', 'Lhasa');
    await sortPlans(page, "Travel time", "total");
});
```

## REQ-4.2.3.spec.ts

Source : `tests/REQ-4.2.3.spec.ts`

```typescript
// requirement: REQ-4.2.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, search, sortPlans } from './helpers';
test("REQ-4.2.3: Toggle transfer Arrival Time", async ({ page }) => {
    await entry(page);
    await search(page, 'Yancheng', 'Lhasa');
    await sortPlans(page, "Arrival Time", "arrival");
});
```

## REQ-5.1.1.spec.ts

Source : `tests/REQ-5.1.1.spec.ts`

```typescript
// requirement: REQ-5.1.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-5.1.1: Open authenticated personal center", async ({ page }) => {
  await entry(page);
  await login(page, 'personal_center_user');
  await center(page);
  await expect(page.getByRole('navigation', { name: 'Personal center menu', exact: true })).toBeVisible();
  await expect(region(page, 'Notice')).toContainText('personal_center_user');
});
```

## REQ-5.1.2.spec.ts

Source : `tests/REQ-5.1.2.spec.ts`

```typescript
// requirement: REQ-5.1.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, region, login, center } from './helpers';
test("REQ-5.1.2: Intercept logged-out personal center", async ({ page }) => {
    await entry(page);
    await link(page, 'My 12306').click();
    await expect(page.getByPlaceholder('Email/Username/Mobile number', { exact: true })).toBeVisible();
    await expect(page.getByPlaceholder('Password', { exact: true })).toBeVisible();
    await expect(button(page, 'LOGIN')).toBeVisible();
});
test("REQ-5.1.2: Enter authenticated personal center", async ({ page }) => {
    await entry(page);
    await login(page, 'personal_center_user');
    await center(page);
    for (const name of ['Personal Center', 'Order center', 'Personal', 'Information management'])
        await expect(link(page.getByRole('navigation', { name: 'Personal center menu', exact: true }), name)).toBeVisible();
    await expect(region(page, 'Notice')).toContainText('personal_center_user');
    await expect(region(page, 'Notice').getByRole('img', { name: 'Notice', exact: true })).toBeVisible();
});
```

## REQ-5.1.3.spec.ts

Source : `tests/REQ-5.1.3.spec.ts`

```typescript
// requirement: REQ-5.1.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region, login, center, defaultResults, booking } from './helpers';
test("REQ-5.1.3: Book from personal notice", async ({ page }) => {
    await entry(page);
    await login(page, 'personal_center_user');
    await center(page);
    await link(region(page, 'Notice'), 'ticket booking').click();
    await defaultResults(page);
});
```

## REQ-5.2.1.spec.ts

Source : `tests/REQ-5.2.1.spec.ts`

```typescript
// requirement: REQ-5.2.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-5.2.1: Open ticket-order categories", async ({ page }) => {
  await entry(page);
  await login(page, 'orders_empty_user');
  await orders(page, 'Uncompleted orders');
  for (const name of ['Uncompleted orders', 'Upcoming trips', 'History orders']) await expect(page.getByRole('tab', { name, exact: true })).toBeVisible();
});
```

## REQ-5.2.2.spec.ts

Source : `tests/REQ-5.2.2.spec.ts`

```typescript
// requirement: REQ-5.2.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, login, orders, defaultResults } from './helpers';
test("REQ-5.2.2: Show empty Uncompleted orders", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "Uncompleted orders");
    for (const name of ['Uncompleted orders', 'Upcoming trips', 'History orders'])
        await expect(page.getByRole('tab', { name, exact: true })).toHaveCount(1);
    await expect(page.getByRole('tab', { name: "Uncompleted orders", exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await text(page, "You don't have uncompleted orders.");
});
test("REQ-5.2.2: Search from empty Uncompleted orders", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "Uncompleted orders");
    await link(page, "You can book your tickets and plan your trips.").click();
    await defaultResults(page);
});
```

## REQ-5.2.3.spec.ts

Source : `tests/REQ-5.2.3.spec.ts`

```typescript
// requirement: REQ-5.2.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, login, orders, defaultResults, plans } from './helpers';
test("REQ-5.2.3: Show empty Upcoming trips", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "Upcoming trips");
    for (const name of ['Uncompleted orders', 'Upcoming trips', 'History orders'])
        await expect(page.getByRole('tab', { name, exact: true })).toHaveCount(1);
    await expect(page.getByRole('tab', { name: "Upcoming trips", exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await text(page, "You don't have any bookings or we can't access your bookings at this time.");
});
test("REQ-5.2.3: Search from empty Upcoming trips", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "Upcoming trips");
    await link(page, "You can make travel plans through the ticket reservation function.").click();
    await defaultResults(page);
});
```

## REQ-5.2.4.spec.ts

Source : `tests/REQ-5.2.4.spec.ts`

```typescript
// requirement: REQ-5.2.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, text, login, orders, defaultResults, plans } from './helpers';
test("REQ-5.2.4: Show empty History orders", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "History orders");
    for (const name of ['Uncompleted orders', 'Upcoming trips', 'History orders'])
        await expect(page.getByRole('tab', { name, exact: true })).toHaveCount(1);
    await expect(page.getByRole('tab', { name: "History orders", exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await text(page, "You don't have any bookings or we can't access your bookings at this time.");
    await expect(link(page, 'Search tickets')).toBeVisible();
});
test("REQ-5.2.4: Search from empty History orders", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_empty_user');
    await orders(page, "History orders");
    await link(page, "You can make travel plans through the ticket reservation function.").click();
    await defaultResults(page);
});
```

## REQ-5.3.1.spec.ts

Source : `tests/REQ-5.3.1.spec.ts`

```typescript
// requirement: REQ-5.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-5.3.1: Open unpaid-order view", async ({ page }) => {
  await entry(page);
  await orderSetup(page, 'orders_unpaid_user');
  await orders(page, 'Uncompleted orders');
  await expect(button(row(page, 'G1001'), 'Pay')).toBeVisible();
});
```

## REQ-5.3.2.spec.ts

Source : `tests/REQ-5.3.2.spec.ts`

```typescript
// requirement: REQ-5.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, orders, orderSetup, checkHeaders } from './helpers';
test("REQ-5.3.2: Inspect unpaid order table", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_unpaid_user');
    await orders(page, 'Uncompleted orders');
    await checkHeaders(page, ['Train No.', 'Departure date', 'Departure station', 'Arrival station', 'Operation']);
    const r = row(page, 'G1001');
    await expect(r).toContainText('Shanghai');
    await expect(r).toContainText('Beijing');
    await expect(button(r, 'Pay')).toBeVisible();
});
```

## REQ-5.3.3.spec.ts

Source : `tests/REQ-5.3.3.spec.ts`

```typescript
// requirement: REQ-5.3.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, region, orders, payment, orderSetup } from './helpers';
test("REQ-5.3.3: Resume payment by order identity", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_unpaid_user');
    await orders(page, 'Uncompleted orders');
    await button(row(page, 'G1001'), 'Pay').click();
    await expect(region(page, 'Order details')).toContainText('G1001');
    await expect(region(page, 'Payment information')).toBeVisible();
});
```

## REQ-5.4.1.spec.ts

Source : `tests/REQ-5.4.1.spec.ts`

```typescript
// requirement: REQ-5.4.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-5.4.1: Open upcoming-trip filters", async ({ page }) => {
  await entry(page);
  await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
  await orders(page, 'Upcoming trips');
  for (const name of ['Order date type', 'Start date', 'End date']) await expect(field(page, name)).toBeVisible();
  await expect(button(page, 'Search')).toBeVisible();
});
```

## REQ-5.4.2.spec.ts

Source : `tests/REQ-5.4.2.spec.ts`

```typescript
// requirement: REQ-5.4.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, orders, orderSetup, checkHeaders } from './helpers';
test("REQ-5.4.2: Inspect upcoming table", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
    await orders(page, 'Upcoming trips');
    await checkHeaders(page, ['Train No.', 'Departure date', 'Departure station', 'Arrival station', 'Operation']);
    await expect(button(row(page, 'G1001'), 'Refund')).toBeVisible();
});
```

## REQ-5.4.3.spec.ts

Source : `tests/REQ-5.4.3.spec.ts`

```typescript
// requirement: REQ-5.4.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, row, orders, search, booking, orderSetup, fillDates } from './helpers';
test("REQ-5.4.3: Search by departure range", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
    await orders(page, 'Upcoming trips');
    await fillDates(page, '2026-07-21', '2026-08-21', "");
    await expect(row(page, 'G1001')).toBeVisible();
});
test("REQ-5.4.3: Exclude nonmatching date range", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
    await orders(page, 'Upcoming trips');
    await fillDates(page, '2026-07-23', '2026-08-21', "G1001");
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await expect(row(page, 'G1001')).not.toBeVisible();
});
test("REQ-5.4.3: Exclude nonmatching keyword", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
    await orders(page, 'Upcoming trips');
    await fillDates(page, '2026-07-21', '2026-08-21', "Z9999");
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await expect(row(page, 'G1001')).not.toBeVisible();
});
test("REQ-5.4.3: Reject invalid upcoming keyword", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_upcoming_user', '2026-07-22', true);
    await orders(page, 'Upcoming trips');
    await page.getByPlaceholder('Order number/train number/name', { exact: true }).fill('***');
    await button(page, 'Search').click();
    await text(page, 'Please enter a valid search condition.');
});
```

## REQ-5.5.spec.ts

Source : `tests/REQ-5.5.spec.ts`

```typescript
// requirement: REQ-5.5
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, row, region, orders, orderSetup } from './helpers';
test("REQ-5.5: Refund and inspect history", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_refund_user', '2026-07-22', true, 'G2002');
    await orders(page, 'Upcoming trips');
    await button(row(page, 'G2002'), 'Refund').click();
    await expect(region(page, 'Refund information')).toContainText('G2002');
    await expect(region(page, 'Refund information')).toContainText('Refund amount');
    await button(page, 'Confirm refund').click();
    await expect.poll(async () => (await page.getByRole('status').filter({ visible: true }).allTextContents())
        .some(message => message.includes('Refund successful'))).toBe(true);
    await link(page, 'View History orders').click();
    await expect(row(page, 'G2002')).toContainText('refunded');
    await page.reload();
    await expect(row(page, 'G2002')).toContainText('refunded');
});
```

## REQ-5.6.spec.ts

Source : `tests/REQ-5.6.spec.ts`

```typescript
// requirement: REQ-5.6
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, login, center } from './helpers';
test("REQ-5.6: Open Upcoming trips through Refund quick entry", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_upcoming_user');
    await link(page.getByRole('navigation'), 'Booking').hover();
    await link(page, 'Refund').click();
    await expect(link(page.getByRole('navigation', { name: 'Personal center menu', exact: true }), 'Order center')).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Upcoming trips', exact: true })).toHaveAttribute('aria-selected', 'true');
});
```

## REQ-5.7.1.spec.ts

Source : `tests/REQ-5.7.1.spec.ts`

```typescript
// requirement: REQ-5.7.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-5.7.1: Open historical-order filters", async ({ page }) => {
  await entry(page);
  await login(page, 'orders_history_user');
  await orders(page, 'History orders');
  for (const name of ['Order date type', 'Start date', 'End date']) await expect(field(page, name)).toBeVisible();
  await expect(button(page, 'Search')).toBeVisible();
});
```

## REQ-5.7.2.spec.ts

Source : `tests/REQ-5.7.2.spec.ts`

```typescript
// requirement: REQ-5.7.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, row, login, orders, checkHeaders } from './helpers';
test("REQ-5.7.2: Inspect completed historical order", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_history_user');
    await orders(page, 'History orders');
    await checkHeaders(page, ['Train Information', 'Passenger Information', 'Seat Information', 'Price', 'Status', 'Total Price']);
    await expect(row(page, 'G1001')).toContainText('completed');
});
```

## REQ-5.7.3.spec.ts

Source : `tests/REQ-5.7.3.spec.ts`

```typescript
// requirement: REQ-5.7.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, row, login, orders, search, booking, fillDates } from './helpers';
test("REQ-5.7.3: Search history departure range", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_history_user');
    await orders(page, 'History orders');
    await fillDates(page, '2026-07-19', '2026-07-21', "");
    await expect(row(page, 'G1001')).toBeVisible();
});
test("REQ-5.7.3: Exclude history outside date range", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_history_user');
    await orders(page, 'History orders');
    await fillDates(page, '2026-07-20', '2026-07-21', "G1001");
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await expect(row(page, 'G1001')).not.toBeVisible();
});
test("REQ-5.7.3: Exclude history nonmatching keyword", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_history_user');
    await orders(page, 'History orders');
    await fillDates(page, '2026-07-19', '2026-07-21', "Z9999");
    await expect(page.getByRole('img', { name: 'No orders', exact: true })).toBeVisible();
    await expect(row(page, 'G1001')).not.toBeVisible();
});
test("REQ-5.7.3: Reject invalid history keyword", async ({ page }) => {
    await entry(page);
    await login(page, 'orders_history_user');
    await orders(page, 'History orders');
    await page.getByPlaceholder('Order number/train number/name', { exact: true }).fill('***');
    await button(page, 'Search').click();
    await text(page, 'Please enter a valid search condition.');
});
```

## REQ-5.8.1.spec.ts

Source : `tests/REQ-5.8.1.spec.ts`

```typescript
// requirement: REQ-5.8.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region, login, home, center, orders, security } from './helpers';
test("REQ-5.8.1: Quick entry to Order center", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await home(page);
    await link(page, 'My 12306').hover();
    const q = region(page, 'My 12306 quick entries');
    for (const name of ['Order center', 'User information', 'Account security', 'My passengers'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "Order center").click();
    await expect(page.getByRole('tab', { name: 'Uncompleted orders', exact: true })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Upcoming trips', exact: true })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'History orders', exact: true })).toBeVisible();
});
```

## REQ-5.8.2.spec.ts

Source : `tests/REQ-5.8.2.spec.ts`

```typescript
// requirement: REQ-5.8.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region, login, home, center, security } from './helpers';
test("REQ-5.8.2: Quick entry to User information", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await home(page);
    await link(page, 'My 12306').hover();
    const q = region(page, 'My 12306 quick entries');
    for (const name of ['Order center', 'User information', 'Account security', 'My passengers'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "User information").click();
    await expect(region(page, 'Essential information')).toBeVisible();
});
```

## REQ-5.8.3.spec.ts

Source : `tests/REQ-5.8.3.spec.ts`

```typescript
// requirement: REQ-5.8.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region, login, home, center, security } from './helpers';
test("REQ-5.8.3: Quick entry to Account security", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await home(page);
    await link(page, 'My 12306').hover();
    const q = region(page, 'My 12306 quick entries');
    for (const name of ['Order center', 'User information', 'Account security', 'My passengers'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "Account security").click();
    await expect(region(page, 'Security mailbox')).toBeVisible();
});
```

## REQ-5.8.4.spec.ts

Source : `tests/REQ-5.8.4.spec.ts`

```typescript
// requirement: REQ-5.8.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, region, login, home, center, security } from './helpers';
test("REQ-5.8.4: Quick entry to My passengers", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await home(page);
    await link(page, 'My 12306').hover();
    const q = region(page, 'My 12306 quick entries');
    for (const name of ['Order center', 'User information', 'Account security', 'My passengers'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "My passengers").click();
    await expect(button(page, 'Add new passengers')).toBeVisible();
});
```

## REQ-6.1.spec.ts

Source : `tests/REQ-6.1.spec.ts`

```typescript
// requirement: REQ-6.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, region, login, section } from './helpers';
test("REQ-6.1: Inspect personal information", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await section(page, 'Personal', 'User information');
    for (const value of ['Account number', 'Name', 'Gender', 'Nationality', 'ID type', 'ID number', 'Foreign passport'])
        await expect(region(page, 'Essential information')).toContainText(value);
    await expect(region(page, 'Contact information')).toContainText('Email');
    await expect(region(page, 'Additional information')).toContainText('Passenger type');
    await expect(region(page, 'Additional information')).toContainText('Adult');
});
```

## REQ-6.2.spec.ts

Source : `tests/REQ-6.2.spec.ts`

```typescript
// requirement: REQ-6.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, login, home, section, PASS } from './helpers';
test("REQ-6.2: Reject invalid essential password", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_invalid_password_user');
    await section(page, 'Personal', 'User information');
    const r = region(page, 'Essential information');
    await button(r, 'Edit').click();
    await field(r, 'Password').fill('bad');
    await button(r, 'Save').click();
    await expect(r).toContainText('Please enter a valid password.');
    await expect(button(r, 'Save')).toBeVisible();
    await page.reload();
    await expect(r).toContainText('Male');
    await home(page);
    await link(page, 'Sign Out').click();
    await login(page, 'profile_invalid_password_user');
});
```

## REQ-6.3.1.spec.ts

Source : `tests/REQ-6.3.1.spec.ts`

```typescript
// requirement: REQ-6.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, region, login, section } from './helpers';
test("REQ-6.3.1: Save contact email", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_contact_user');
    await section(page, 'Personal', 'User information');
    const r = region(page, 'Contact information');
    await button(r, 'Edit').click();
    await field(r, 'Email').fill('profile_contact_next@example.com');
    await button(r, 'Save').click();
    await expect(r).toContainText('profile_contact_next@example.com');
    await expect(button(r, 'Edit')).toBeVisible();
    await page.reload();
    await expect(r).toContainText('profile_contact_next@example.com');
});
```

## REQ-6.3.2.spec.ts

Source : `tests/REQ-6.3.2.spec.ts`

```typescript
// requirement: REQ-6.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, region, login, section } from './helpers';
test("REQ-6.3.2: Save passenger type", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_additional_user');
    await section(page, 'Personal', 'User information');
    const r = region(page, 'Additional information');
    await button(r, 'Edit').click();
    await field(r, 'Passenger type').selectOption({ label: 'Child' });
    await button(r, 'Save').click();
    await expect(r).toContainText('Child');
    await expect(button(r, 'Edit')).toBeVisible();
    await page.reload();
    await expect(r).toContainText('Child');
});
```

## REQ-6.4.spec.ts

Source : `tests/REQ-6.4.spec.ts`

```typescript
// requirement: REQ-6.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, text, login, home, security, PASS } from './helpers';
test("REQ-6.4: Persist changed login password", async ({ page }) => {
    await entry(page);
    await login(page, 'security_password_change_user');
    await security(page, 'password');
    await field(page, 'Current password:').fill(PASS);
    await field(page, 'New password:').fill(PASS + 'X');
    await field(page, 'Confirm your password:').fill(PASS + 'X');
    await button(page, 'Determine').click();
    await text(page, 'Password changed successfully.');
    await home(page);
    await link(page, 'Sign Out').click();
    await login(page, 'security_password_change_user', PASS + 'X');
});
test("REQ-6.4: Reject empty password change", async ({ page }) => {
    await entry(page);
    await login(page, 'security_password_user');
    await security(page, 'password');
    await field(page, 'Current password:').fill("");
    await field(page, 'New password:').fill("");
    await field(page, 'Confirm your password:').fill("");
    await button(page, 'Determine').click();
    await text(page, "Please fill in all password fields.");
    await home(page);
    await link(page, 'Sign Out').click();
    await login(page, 'security_password_user');
});
test("REQ-6.4: Reject incorrect current password", async ({ page }) => {
    await entry(page);
    await login(page, 'security_password_user');
    await security(page, 'password');
    await field(page, 'Current password:').fill("WrongPassword123!");
    await field(page, 'New password:').fill("Password123!X");
    await field(page, 'Confirm your password:').fill("Password123!X");
    await button(page, 'Determine').click();
    await text(page, "Incorrect current password.");
    await home(page);
    await link(page, 'Sign Out').click();
    await login(page, 'security_password_user');
});
test("REQ-6.4: Reject mismatched new passwords", async ({ page }) => {
    await entry(page);
    await login(page, 'security_password_user');
    await security(page, 'password');
    await field(page, 'Current password:').fill("Password123!");
    await field(page, 'New password:').fill("Password123!X");
    await field(page, 'Confirm your password:').fill("Password123!Mismatch");
    await button(page, 'Determine').click();
    await text(page, "New passwords do not match.");
    await home(page);
    await link(page, 'Sign Out').click();
    await login(page, 'security_password_user');
});
```

## REQ-6.5.spec.ts

Source : `tests/REQ-6.5.spec.ts`

```typescript
// requirement: REQ-6.5
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, login, security } from './helpers';
test("REQ-6.5: Persist security email", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_mailbox_update_user');
    await security(page, 'mailbox');
    await field(page, 'New e-mail:').fill("profile_user_next@example.com");
    await field(page, 'Confirm your password:').fill("Password123!");
    await button(page, 'Determine').click();
    await text(page, "Security mailbox updated successfully.");
    await text(page, 'profile_user_next@example.com');
    await page.reload();
    await text(page, 'profile_user_next@example.com');
});
test("REQ-6.5: Reject empty mailbox change", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await security(page, 'mailbox');
    await field(page, 'New e-mail:').fill("");
    await field(page, 'Confirm your password:').fill("");
    await button(page, 'Determine').click();
    await text(page, "Please fill in the new email and password.");
    await page.reload();
    await text(page, 'profile_user@example.com');
});
test("REQ-6.5: Reject wrong mailbox password", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await security(page, 'mailbox');
    await field(page, 'New e-mail:').fill("profile_user_next@example.com");
    await field(page, 'Confirm your password:').fill("WrongPassword123!");
    await button(page, 'Determine').click();
    await text(page, "Incorrect password.");
    await page.reload();
    await text(page, 'profile_user@example.com');
});
test("REQ-6.5: Reject invalid mailbox email", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await security(page, 'mailbox');
    await field(page, 'New e-mail:').fill("invalid-email");
    await field(page, 'Confirm your password:').fill("Password123!");
    await button(page, 'Determine').click();
    await text(page, "Invalid email address format.");
    await page.reload();
    await text(page, 'profile_user@example.com');
});
```

## REQ-6.6.spec.ts

Source : `tests/REQ-6.6.spec.ts`

```typescript
// requirement: REQ-6.6
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, login, section } from './helpers';
test("REQ-6.6: Reject empty mobile change", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await section(page, 'Personal', 'Verify mobile number');
    await expect(field(page, 'Region code').getByRole('option', { name: '(+86)', exact: true, selected: true })).toHaveCount(1);
    await expect(page.getByText(/\(\+86\).*138\*{4}00(?:30|32)/)).toBeVisible();
    await page.getByPlaceholder('new mobile number.', { exact: true }).fill("");
    await field(page, 'Confirm your password:').fill("");
    await button(page, 'Determine').click();
    await text(page, "Please fill in the new mobile number and password.");
    await expect(page.getByText(/\(\+86\).*138\*{4}0030/)).toBeVisible();
});
test("REQ-6.6: Reject wrong mobile password", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await section(page, 'Personal', 'Verify mobile number');
    await expect(field(page, 'Region code').getByRole('option', { name: '(+86)', exact: true, selected: true })).toHaveCount(1);
    await expect(page.getByText(/\(\+86\).*138\*{4}00(?:30|32)/)).toBeVisible();
    await page.getByPlaceholder('new mobile number.', { exact: true }).fill("13800000031");
    await field(page, 'Confirm your password:').fill("WrongPassword123!");
    await button(page, 'Determine').click();
    await text(page, "Incorrect password.");
    await expect(page.getByText(/\(\+86\).*138\*{4}0030/)).toBeVisible();
});
test("REQ-6.6: Reject invalid mobile", async ({ page }) => {
    await entry(page);
    await login(page, 'profile_user');
    await section(page, 'Personal', 'Verify mobile number');
    await expect(field(page, 'Region code').getByRole('option', { name: '(+86)', exact: true, selected: true })).toHaveCount(1);
    await expect(page.getByText(/\(\+86\).*138\*{4}00(?:30|32)/)).toBeVisible();
    await page.getByPlaceholder('new mobile number.', { exact: true }).fill("123");
    await field(page, 'Confirm your password:').fill("Password123!");
    await button(page, 'Determine').click();
    await text(page, "Invalid mobile number format.");
    await expect(page.getByText(/\(\+86\).*138\*{4}0030/)).toBeVisible();
});
```

## REQ-7.1.spec.ts

Source : `tests/REQ-7.1.spec.ts`

```typescript
// requirement: REQ-7.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, login, passengerPage, checkHeaders } from './helpers';
test("REQ-7.1: Inspect passenger table and protected holder", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await checkHeaders(page, ['All', 'Name', 'ID type', 'ID number', 'Mobile number', 'Operation']);
    await expect(button(row(page, 'passenger_manager_user'), 'Delete')).toHaveCount(0);
});
```

## REQ-7.2.spec.ts

Source : `tests/REQ-7.2.spec.ts`

```typescript
// requirement: REQ-7.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, row, login, passengerPage, addPassenger, manager } from './helpers';
test("REQ-7.2: Add passenger with durable identity", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await addPassenger(page, 'Added Passenger', 'P20269996');
    await text(page, 'Passenger added successfully.');
    await expect(row(page, 'P20269996')).toHaveCount(1);
    await expect(row(page, 'P20269996')).toContainText('Added Passenger');
    await page.reload();
    await expect(row(page, 'P20269996')).toHaveCount(1);
});
test("REQ-7.2: Reject empty passenger form", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await button(page, 'Add new passengers').click();
    const d = page.getByRole('dialog', { name: 'Add new passengers', exact: true });
    for (const label of ['Nationality', 'Name', 'Passport number', 'Passport expiration date', 'Date of birth', 'Email address', 'Mobile number', 'Passenger type'])
        await expect(field(d, label)).toBeVisible();
    await expect(d.getByRole('group', { name: 'Gender', exact: true })).toBeVisible();
    await expect(button(d, 'Cancel')).toBeVisible();
    await button(d, 'Determine').click();
    await text(page, 'Please fill in all required fields.');
    await expect(d).toBeVisible();
});
test("REQ-7.2: Reject duplicate passenger passport", async ({ page }) => {
    await entry(page);
    await manager(page);
    await addPassenger(page, "Duplicate Passenger", 'P20269999', {}, false);
    await text(page, "Passport number already exists.");
    await expect(page.getByRole('dialog', { name: 'Add new passengers', exact: true })).toBeVisible();
    await expect(page.getByRole('row').filter({ hasText: "Duplicate Passenger" })).toHaveCount(0);
});
test("REQ-7.2: Reject passenger invalid email", async ({ page }) => {
    await entry(page);
    await manager(page);
    await addPassenger(page, "Invalid Email Passenger", 'P20260013', { "email": "invalid-email" }, false);
    await text(page, "Invalid email address format.");
    await expect(page.getByRole('dialog', { name: 'Add new passengers', exact: true })).toBeVisible();
    await expect(page.getByRole('row').filter({ hasText: "Invalid Email Passenger" })).toHaveCount(0);
});
```

## REQ-7.3.1.spec.ts

Source : `tests/REQ-7.3.1.spec.ts`

```typescript
// requirement: REQ-7.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, login, passengerPage, addPassenger } from './helpers';
test("REQ-7.3.1: Confirm passenger deletion", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await addPassenger(page, 'Delete Passenger', 'P20269981');
    await button(row(page, 'P20269981'), 'Delete').click();
    const d = page.getByRole('dialog', { name: 'Are you sure you want to delete this passenger?', exact: true });
    await expect(d).toBeVisible();
    await button(d, 'Confirm').click();
    await expect(d).not.toBeVisible();
    await text(page, 'Passenger deleted successfully.');
    await expect(row(page, 'P20269981')).toHaveCount(0);
    await page.reload();
    await expect(row(page, 'P20269981')).toHaveCount(0);
});
```

## REQ-7.3.2.spec.ts

Source : `tests/REQ-7.3.2.spec.ts`

```typescript
// requirement: REQ-7.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, login, passengerPage, addPassenger } from './helpers';
test("REQ-7.3.2: Dismiss passenger deletion", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await addPassenger(page, 'Cancel Passenger', 'P20269982');
    await button(row(page, 'P20269982'), 'Delete').click();
    const d = page.getByRole('dialog', { name: 'Are you sure you want to delete this passenger?', exact: true });
    await expect(d).toBeVisible();
    await button(d, 'Cancel').click();
    await expect(d).not.toBeVisible();
    await expect(row(page, 'P20269982')).toBeVisible();
    await page.reload();
    await expect(row(page, 'P20269982')).toBeVisible();
});
```

## REQ-7.4.spec.ts

Source : `tests/REQ-7.4.spec.ts`

```typescript
// requirement: REQ-7.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, login, passengerPage, addPassenger } from './helpers';
test("REQ-7.4: Select all protects holder", async ({ page }) => {
    await entry(page);
    await login(page, 'passenger_manager_user');
    await passengerPage(page);
    await addPassenger(page, 'Batch Passenger One', 'P20269983');
    await addPassenger(page, 'Batch Passenger Two', 'P20269984');
    await page.getByRole('checkbox', { name: 'All', exact: true }).check();
    await button(page, 'Batch deletion').click();
    const d = page.getByRole('dialog', { name: 'Are you sure you want to delete the selected passengers?', exact: true });
    await expect(d).toBeVisible();
    await button(d, 'Confirm').click();
    await expect(d).not.toBeVisible();
    await text(page, 'Passengers deleted successfully.');
    await expect(row(page, 'P20269983')).toHaveCount(0);
    await expect(row(page, 'P20269984')).toHaveCount(0);
    await expect(row(page, 'passenger_manager_user')).toBeVisible();
});
```

## REQ-7.5.1.spec.ts

Source : `tests/REQ-7.5.1.spec.ts`

```typescript
// requirement: REQ-7.5.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, addPassenger, manager } from './helpers';
test("REQ-7.5.1: Search passenger name", async ({ page }) => {
    await entry(page);
    await manager(page);
    await addPassenger(page, 'Cancel Passenger', 'P20269982');
    await page.getByPlaceholder('Please enter passenger name', { exact: true }).fill('Passenger Example');
    await button(page, 'Search').click();
    await expect(row(page, 'P20269999')).toContainText('Passenger Example');
    await expect(row(page, 'P20269982')).not.toBeVisible();
});
test("REQ-7.5.1: Search passenger ID", async ({ page }) => {
    await entry(page);
    await manager(page);
    await addPassenger(page, 'Cancel Passenger', 'P20269982');
    await page.getByPlaceholder('Please enter passenger name', { exact: true }).fill('P20269999');
    await button(page, 'Search').click();
    await expect(row(page, 'P20269999')).toContainText('Passenger Example');
    await expect(row(page, 'P20269982')).not.toBeVisible();
});
```

## REQ-7.5.2.spec.ts

Source : `tests/REQ-7.5.2.spec.ts`

```typescript
// requirement: REQ-7.5.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, search, addPassenger, manager } from './helpers';
test("REQ-7.5.2: Clear passenger search", async ({ page }) => {
    await entry(page);
    await manager(page);
    await addPassenger(page, 'Cancel Passenger', 'P20269982');
    await page.getByPlaceholder('Please enter passenger name', { exact: true }).fill('Passenger Example');
    await button(page, 'Search').click();
    await expect(row(page, 'P20269982')).not.toBeVisible();
    await button(page, '×').click();
    await expect(page.getByPlaceholder('Please enter passenger name', { exact: true })).toHaveValue('');
    await expect(row(page, 'P20269999')).toBeVisible();
    await expect(row(page, 'P20269982')).toBeVisible();
});
```

## REQ-8.1.1.spec.ts

Source : `tests/REQ-8.1.1.spec.ts`

```typescript
// requirement: REQ-8.1.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-8.1.1: Open booking quick-login entry", async ({ page }) => {
  await entry(page);
  await search(page);
  await button(row(page, 'G1001'), 'Book').click();
  const dialog = page.getByRole('dialog', { name: 'Login', exact: true });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByPlaceholder('Email/Username/Mobile number', { exact: true })).toBeVisible();
  await expect(dialog.getByPlaceholder('Password', { exact: true })).toBeVisible();
  await expect(button(dialog, 'LOGIN')).toBeVisible();
});
```

## REQ-8.1.2.spec.ts

Source : `tests/REQ-8.1.2.spec.ts`

```typescript
// requirement: REQ-8.1.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, login, search, booking } from './helpers';
test("REQ-8.1.2: Require quick login before booking", async ({ page }) => {
    await entry(page);
    await search(page);
    await button(row(page, 'G1001'), 'Book').click();
    const d = page.getByRole('dialog', { name: 'Login', exact: true });
    await expect(d.getByRole('img', { name: 'Login', exact: true })).toBeVisible();
    await expect(d.getByRole('heading', { name: 'Login', exact: true })).toBeVisible();
    await expect(d.getByPlaceholder('Email/Username/Mobile number', { exact: true })).toBeVisible();
    await expect(d.getByPlaceholder('Password', { exact: true })).toBeVisible();
    await expect(button(d, 'LOGIN')).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Train Information:', exact: true })).not.toBeVisible();
});
```

## REQ-8.1.3.spec.ts

Source : `tests/REQ-8.1.3.spec.ts`

```typescript
// requirement: REQ-8.1.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, row, login, search } from './helpers';
test("REQ-8.1.3: Open recovery from quick login", async ({ page }) => {
    await entry(page);
    await search(page);
    await button(row(page, 'G1001'), 'Book').click();
    await link(page.getByRole('dialog', { name: 'Login', exact: true }), "Forgot your password").click();
    await expect(field(page, 'Email:')).toBeVisible();
    await expect(field(page, 'ID number:')).toBeVisible();
    await expect(button(page, 'submit')).toBeVisible();
});
```

## REQ-8.1.4.spec.ts

Source : `tests/REQ-8.1.4.spec.ts`

```typescript
// requirement: REQ-8.1.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, row, login, search } from './helpers';
test("REQ-8.1.4: Open registration from quick login", async ({ page }) => {
    await entry(page);
    await search(page);
    await button(row(page, 'G1001'), 'Book').click();
    await link(page.getByRole('dialog', { name: 'Login', exact: true }), "No account yet? Register now.").click();
    for (const label of ['Username', 'Password', 'Confirm Password'])
        await expect(field(page, label)).toBeVisible();
    await expect(button(page, 'Register')).toBeVisible();
});
```

## REQ-8.2.1.spec.ts

Source : `tests/REQ-8.2.1.spec.ts`

```typescript
// requirement: REQ-8.2.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-8.2.1: Open selected-journey booking form", async ({ page }) => {
  await entry(page);
  await booking(page, 'bookable_user');
  await expect(region(page, 'Train Information')).toContainText('G1001');
  await expect(button(page, 'Place order')).toBeVisible();
});
```

## REQ-8.2.2.spec.ts

Source : `tests/REQ-8.2.2.spec.ts`

```typescript
// requirement: REQ-8.2.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, region, booking } from './helpers';
test("REQ-8.2.2: Inspect selected train and availability", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await expect(page.getByRole('heading', { name: 'Train Information:', exact: true })).toBeVisible();
    for (const value of ['G1001', 'Shanghai', 'Beijing', '2026-07-21', 'business-class seat ( ￥1870.0 ) 32% off 1 left', 'first-class seat ( ￥967.0 ) 24% off None left', 'second-class seat ( ￥576.0 ) 27% off None left', 'standing ticket ( ￥576.0 ) 27% off Enough left'])
        await expect(region(page, 'Train Information')).toContainText(value);
    await expect(button(page, 'Place order')).toBeVisible();
});
```

## REQ-8.2.3.1.spec.ts

Source : `tests/REQ-8.2.3.1.spec.ts`

```typescript
// requirement: REQ-8.2.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, row, booking, checkHeaders } from './helpers';
test("REQ-8.2.3.1: Select and configure booking passenger", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await page.getByRole('checkbox', { name: 'Passenger Example', exact: true }).check();
    const table = page.getByRole('table', { name: 'Booking passengers', exact: true });
    await checkHeaders(table, ['Ticket class', 'Ticket type', 'Name', 'ID type', 'ID number', 'Nationality', 'Operation']);
    const r = row(table, 'P20269997');
    await expect(r).toHaveCount(1);
    await expect(r).toContainText('Passenger Example');
    await field(r, 'Ticket class').selectOption({ label: 'Business-class seat' });
    await field(r, 'Ticket type').selectOption({ label: 'Adult' });
    await expect(field(r, 'Ticket class').getByRole('option', { name: 'Business-class seat', exact: true, selected: true })).toHaveCount(1);
    await expect(field(r, 'Ticket type').getByRole('option', { name: 'Adult', exact: true, selected: true })).toHaveCount(1);
    await expect(button(r, 'Delete')).toBeVisible();
    await expect(button(page, 'Place order')).toBeVisible();
});
```

## REQ-8.2.3.2.spec.ts

Source : `tests/REQ-8.2.3.2.spec.ts`

```typescript
// requirement: REQ-8.2.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, booking } from './helpers';
test("REQ-8.2.3.2: Remove selected booking passenger", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await page.getByRole('checkbox', { name: 'Passenger Example', exact: true }).check();
    const table = page.getByRole('table', { name: 'Booking passengers', exact: true });
    await button(row(table, 'P20269997'), 'Delete').click();
    await expect(row(table, 'P20269997')).toHaveCount(0);
    await button(page, 'Place order').click();
    await text(page, 'Please select at least one passenger.');
    await expect(page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true })).not.toBeVisible();
});
```

## REQ-8.2.4.spec.ts

Source : `tests/REQ-8.2.4.spec.ts`

```typescript
// requirement: REQ-8.2.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, booking } from './helpers';
test("REQ-8.2.4: Read booking terms", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await link(page, 'I have read and agree to the Terms of Service').click();
    await expect(page.getByRole('heading', { name: 'Terms of Service', exact: true })).toBeVisible();
});
```

## REQ-8.3.1.spec.ts

Source : `tests/REQ-8.3.1.spec.ts`

```typescript
// requirement: REQ-8.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-8.3.1: Open booking confirmation state", async ({ page }) => {
  await entry(page);
  await confirmation(page, 'booking_submit_user');
  const dialog = page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true });
  await expect(dialog).toContainText('G1001');
  await expect(dialog).toContainText('Passenger Example');
  await expect(button(dialog, 'Confirm')).toBeVisible();
  await expect(button(dialog, 'Edit')).toBeVisible();
});
```

## REQ-8.3.2.spec.ts

Source : `tests/REQ-8.3.2.spec.ts`

```typescript
// requirement: REQ-8.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, field, text, row, booking, confirmation } from './helpers';
test("REQ-8.3.2: Open confirmation for available seat", async ({ page }) => {
    await entry(page);
    await confirmation(page, 'booking_submit_user');
    const d = page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true });
    await expect(d).toContainText('G1001');
    await expect(d).toContainText('Passenger Example');
    await expect(button(d, 'Confirm')).toBeVisible();
    await expect(button(d, 'Edit')).toBeVisible();
});
test("REQ-8.3.2: Reject no passenger", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await button(page, 'Place order').click();
    await text(page, "Please select at least one passenger.");
    await expect(page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true })).not.toBeVisible();
});
test("REQ-8.3.2: Reject unavailable ticket class", async ({ page }) => {
    await entry(page);
    await booking(page, 'bookable_user');
    await page.getByRole('checkbox', { name: 'Passenger Example', exact: true }).check();
    await field(row(page.getByRole('table', { name: 'Booking passengers', exact: true }), 'P20269997'), 'Ticket class').selectOption({ label: 'Second-class seat' });
    await button(page, 'Place order').click();
    await text(page, "Sorry, there are no tickets available for the selected ticket class.");
    await expect(page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true })).not.toBeVisible();
});
```

## REQ-8.3.3.1.spec.ts

Source : `tests/REQ-8.3.3.1.spec.ts`

```typescript
// requirement: REQ-8.3.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, region, confirmation, payment } from './helpers';
test("REQ-8.3.3.1: Confirm order and reach payment", async ({ page }) => {
    await entry(page);
    await confirmation(page, 'booking_confirm_user');
    await button(page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true }), 'Confirm').click();
    await text(page, 'Order submitted successfully.');
    await expect(region(page, 'Order details')).toContainText('G1001');
    await expect(region(page, 'Order details')).toContainText('Passenger Example');
});
```

## REQ-8.3.3.2.spec.ts

Source : `tests/REQ-8.3.3.2.spec.ts`

```typescript
// requirement: REQ-8.3.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, orders, confirmation } from './helpers';
test("REQ-8.3.3.2: Edit without submitting", async ({ page }) => {
    await entry(page);
    await confirmation(page, 'booking_edit_user');
    const d = page.getByRole('dialog', { name: 'Please confirm the following information.', exact: true });
    await button(d, 'Edit').click();
    await expect(d).not.toBeVisible();
    await expect(page.getByRole('heading', { name: 'Train Information:', exact: true })).toBeVisible();
    await expect(button(page, 'Place order')).toBeVisible();
    await orders(page, 'Uncompleted orders');
    await expect(row(page, 'G1001')).toHaveCount(0);
});
```

## REQ-8.4.spec.ts

Source : `tests/REQ-8.4.spec.ts`

```typescript
// requirement: REQ-8.4
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, text, region, payment } from './helpers';
test("REQ-8.4: Show consistent payment and running countdown", async ({ page }) => {
    await entry(page);
    await payment(page, 'booking_payment_user');
    await text(page, 'Seats are locked, Time remained to complete your payment:', false);
    const d = region(page, 'Order details');
    for (const value of ['G1001', 'Passenger Example', 'P20269993', 'Business-class seat'])
        await expect(d).toContainText(value);
    await text(page, 'Total: ￥1870.00');
    const c = region(page, 'Payment countdown');
    await expect(c).toHaveText(/^\d{2}:\d{2}$/);
    const seconds = (s: string) => { const [m, v] = s.trim().split(':').map(Number); expect(v).toBeLessThan(60); return m * 60 + v; };
    const initial = seconds(await c.innerText());
    expect(initial).toBeGreaterThanOrEqual(1180);
    expect(initial).toBeLessThanOrEqual(1200);
    await expect.poll(async () => seconds(await c.innerText()), { timeout: 6000 }).toBeLessThan(initial);
    const before = seconds(await c.innerText());
    await page.reload();
    await expect(c).toHaveText(/^\d{2}:\d{2}$/);
    expect(seconds(await c.innerText())).toBeLessThanOrEqual(before);
});
```

## REQ-8.5.spec.ts

Source : `tests/REQ-8.5.spec.ts`

```typescript
// requirement: REQ-8.5
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, orders, payment } from './helpers';
test("REQ-8.5: Pay and persist upcoming state", async ({ page }) => {
    await entry(page);
    await payment(page, 'booking_paid_user');
    await button(page, 'Pay').click();
    await text(page, 'Payment successful.');
    await orders(page, 'Upcoming trips');
    await expect(row(page, 'G1001')).toContainText('Paid');
    await expect(button(row(page, 'G1001'), 'Refund')).toBeVisible();
    await page.reload();
    await expect(row(page, 'G1001')).toContainText('Paid');
});
```

## REQ-8.6.spec.ts

Source : `tests/REQ-8.6.spec.ts`

```typescript
// requirement: REQ-8.6
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, orders, payment } from './helpers';
test("REQ-8.6: Persist unpaid order category", async ({ page }) => {
    await entry(page);
    await payment(page, 'booking_unpaid_user');
    await orders(page, 'Uncompleted orders');
    await expect(row(page, 'G1001')).toContainText('Unpaid');
    await expect(button(row(page, 'G1001'), 'Pay')).toBeVisible();
    await page.reload();
    await expect(row(page, 'G1001')).toContainText('Unpaid');
    await page.getByRole('tab', { name: 'Upcoming trips', exact: true }).click();
    await expect(row(page, 'G1001')).toHaveCount(0);
});
```

## REQ-8.7.spec.ts

Source : `tests/REQ-8.7.spec.ts`

```typescript
// requirement: REQ-8.7
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, orders, confirmation, payment } from './helpers';
test("REQ-8.7: Cancel persist status and release seat", async ({ page }) => {
    await entry(page);
    await payment(page, 'booking_cancel_user');
    await button(page, 'Cancel').click();
    await text(page, 'Order cancelled successfully.');
    await orders(page, 'Uncompleted orders');
    await expect(row(page, 'G1001')).toContainText('Cancelled');
    await expect(button(row(page, 'G1001'), 'Pay')).toHaveCount(0);
    await page.reload();
    await expect(row(page, 'G1001')).toContainText('Cancelled');
    await confirmation(page, 'booking_cancel_user', true);
});
```

## REQ-8.8.1.spec.ts

Source : `tests/REQ-8.8.1.spec.ts`

```typescript
// requirement: REQ-8.8.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, text, row, center, orders, confirmation, orderSetup } from './helpers';
test("REQ-8.8.1: Confirm order-center cancellation", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_cancel_center_user');
    await orders(page, 'Uncompleted orders');
    await button(row(page, 'G1001'), 'Cancel').click();
    const d = page.getByRole('dialog', { name: 'Are you sure you want to cancel this order?', exact: true });
    await expect(d).toBeVisible();
    await button(d, 'Confirm').click();
    await expect(d).not.toBeVisible();
    await text(page, 'Order cancelled successfully.');
    await expect(row(page, 'G1001')).toContainText('Cancelled');
    await expect(button(row(page, 'G1001'), 'Pay')).toHaveCount(0);
    await confirmation(page, 'orders_cancel_center_user', true);
});
```

## REQ-8.8.2.spec.ts

Source : `tests/REQ-8.8.2.spec.ts`

```typescript
// requirement: REQ-8.8.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, button, row, center, orders, orderSetup } from './helpers';
test("REQ-8.8.2: Dismiss order-center cancellation", async ({ page }) => {
    await entry(page);
    await orderSetup(page, 'orders_unpaid_dismiss_user');
    await orders(page, 'Uncompleted orders');
    await button(row(page, 'G1001'), 'Cancel').click();
    const d = page.getByRole('dialog', { name: 'Are you sure you want to cancel this order?', exact: true });
    await expect(d).toBeVisible();
    await button(d, 'Cancel').click();
    await expect(d).not.toBeVisible();
    await expect(row(page, 'G1001')).toContainText('Unpaid');
    await expect(button(row(page, 'G1001'), 'Pay')).toBeVisible();
});
```

## REQ-9.1.spec.ts

Source : `tests/REQ-9.1.spec.ts`

```typescript
// requirement: REQ-9.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link } from './helpers';
test("REQ-9.1: Browse guide category content", async ({ page }) => {
    await entry(page);
    await link(page.getByRole('navigation'), 'Travel guide').click();
    await expect(page.getByRole('heading', { name: 'How to book tickets online?', exact: true })).toBeVisible();
    for (const name of ['Ticketing', 'Endorsement and refund', 'Miscellaneous']) {
        const t = page.getByRole('tab', { name, exact: true });
        await expect(t).toBeVisible();
        await t.click();
        await expect(t).toHaveAttribute('aria-selected', 'true');
        await expect(page.getByRole('tabpanel', { name, exact: true })).toContainText(/\S+/);
    }
});
```

## REQ-9.2.1.spec.ts

Source : `tests/REQ-9.2.1.spec.ts`

```typescript
// requirement: REQ-9.2.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, button, field, region, row, home, login, center, orders, orderSetup, search, booking, confirmation } from './helpers';

test("REQ-9.2.1: Open travel-guide dropdown", async ({ page }) => {
  await entry(page);
  await link(page.getByRole('navigation'), 'Travel guide').hover();
  const dropdown = region(page, 'Travel guide categories');
  await expect(dropdown).toBeVisible();
  for (const name of ['Ticketing', 'Endorsement and refund', 'Miscellaneous']) await expect(link(region(dropdown, name), 'More')).toBeVisible();
});
```

## REQ-9.2.2.spec.ts

Source : `tests/REQ-9.2.2.spec.ts`

```typescript
// requirement: REQ-9.2.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region, home } from './helpers';
test("REQ-9.2.2: Open all dropdown guide categories", async ({ page }) => {
    await entry(page);
    for (const category of ['Ticketing', 'Endorsement and refund', 'Miscellaneous']) {
        await home(page);
        await link(page.getByRole('navigation'), 'Travel guide').hover();
        const dropdown = region(page, 'Travel guide categories');
        for (const name of ['Ticketing', 'Endorsement and refund', 'Miscellaneous']) {
            const group = region(dropdown, name);
            await expect(group.getByRole('link')).toHaveCount(5);
            await expect(link(group, 'More')).toHaveCount(1);
        }
        await link(region(dropdown, category), 'More').click();
        await expect(page.getByRole('tab', { name: category, exact: true })).toHaveAttribute('aria-selected', 'true');
        await expect(page.getByRole('tabpanel', { name: category, exact: true })).toContainText(/\S+/);
    }
});
```

## REQ-9.2.3.spec.ts

Source : `tests/REQ-9.2.3.spec.ts`

```typescript
// requirement: REQ-9.2.3
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region } from './helpers';
test("REQ-9.2.3: Open dropdown question anchor", async ({ page }) => {
    await entry(page);
    await link(page.getByRole('navigation'), 'Travel guide').hover();
    await link(region(region(page, 'Travel guide categories'), 'Ticketing'), 'How to book tickets online?').click();
    await expect(page.getByRole('tab', { name: 'Ticketing', exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('heading', { name: 'How to book tickets online?', exact: true })).toBeInViewport();
    await expect(page.getByRole('tabpanel', { name: 'Ticketing', exact: true })).toContainText(/\S+/);
});
```

## REQ-9.3.1.spec.ts

Source : `tests/REQ-9.3.1.spec.ts`

```typescript
// requirement: REQ-9.3.1
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region } from './helpers';
test("REQ-9.3.1: Open quick question How to book tickets online?", async ({ page }) => {
    await entry(page);
    const q = region(page, 'Quick Guide');
    for (const name of ['How to book tickets online?', 'How to change or refund tickets?', 'How to check train status?', 'How to use 12306 mobile app?'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "How to book tickets online?").click();
    await expect(page.getByRole('tab', { name: "Ticketing", exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('tabpanel').getByRole('heading', { name: "How to book tickets online?", exact: true })).toBeInViewport();
});
test("REQ-9.3.1: Open quick question How to change or refund tickets?", async ({ page }) => {
    await entry(page);
    const q = region(page, 'Quick Guide');
    for (const name of ['How to book tickets online?', 'How to change or refund tickets?', 'How to check train status?', 'How to use 12306 mobile app?'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "How to change or refund tickets?").click();
    await expect(page.getByRole('tab', { selected: true })).toHaveCount(1);
    await expect(page.getByRole('tabpanel').getByRole('heading', { name: "How to change or refund tickets?", exact: true })).toBeInViewport();
});
test("REQ-9.3.1: Open quick question How to check train status?", async ({ page }) => {
    await entry(page);
    const q = region(page, 'Quick Guide');
    for (const name of ['How to book tickets online?', 'How to change or refund tickets?', 'How to check train status?', 'How to use 12306 mobile app?'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "How to check train status?").click();
    await expect(page.getByRole('tab', { selected: true })).toHaveCount(1);
    await expect(page.getByRole('tabpanel').getByRole('heading', { name: "How to check train status?", exact: true })).toBeInViewport();
});
test("REQ-9.3.1: Open quick question How to use 12306 mobile app?", async ({ page }) => {
    await entry(page);
    const q = region(page, 'Quick Guide');
    for (const name of ['How to book tickets online?', 'How to change or refund tickets?', 'How to check train status?', 'How to use 12306 mobile app?'])
        await expect(link(q, name)).toBeVisible();
    await link(q, "How to use 12306 mobile app?").click();
    await expect(page.getByRole('tab', { selected: true })).toHaveCount(1);
    await expect(page.getByRole('tabpanel').getByRole('heading', { name: "How to use 12306 mobile app?", exact: true })).toBeInViewport();
});
```

## REQ-9.3.2.spec.ts

Source : `tests/REQ-9.3.2.spec.ts`

```typescript
// requirement: REQ-9.3.2
import { expect } from '@playwright/test';
import { test } from './fixtures/test';
import { entry, link, region } from './helpers';
test("REQ-9.3.2: Open guide with Quick Guide More", async ({ page }) => {
    await entry(page);
    await link(region(page, 'Quick Guide'), 'More').click();
    await expect(page.getByRole('tab', { name: 'Ticketing', exact: true })).toHaveAttribute('aria-selected', 'true');
    await expect(page.getByRole('tabpanel').getByRole('heading', { name: 'How to book tickets online?', exact: true })).toBeVisible();
});
```
