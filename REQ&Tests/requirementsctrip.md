# ctrip — spécifications REQ

Fichiers sources regroupés : 97.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
// requirement: REQ-1.1
import { test, expect } from "@playwright/test";
import { field, nav, visible, heading, openHome, installClock } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.1: Show signed-out entry', async ({ page }, testInfo) => {
  await openHome(page);
  await expect(page.getByRole('heading', { name: 'Ctrip Travel', exact: true })).toHaveCount(1);
  await heading(page, 'Ctrip Travel');
  await expect(nav(page).getByRole('link', { name: 'Log in', exact: true })).toHaveCount(1);
  await expect(nav(page).getByRole('link', { name: 'Register', exact: true })).toHaveCount(1);
  await visible(nav(page).getByRole('link', { name: 'Log in', exact: true }));
  await visible(nav(page).getByRole('link', { name: 'Register', exact: true }));
  await visible(page.getByRole('searchbox'));
  await visible(field(page, 'Origin'));
  await visible(field(page, 'Destination'));
});
```

## REQ-1.2.spec.ts

Source : `tests/REQ-1.2.spec.ts`

```typescript
// requirement: REQ-1.2
import { test, expect } from "@playwright/test";
import { field, action, visible, heading, openHome, installClock, openLogin, login } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.2: Open password login', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await heading(page, 'Log in');
  await visible(field(page, 'Account'));
  await visible(field(page, 'Password'));
});

test('REQ-1.2: Switch login modes', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await action(page, 'Verification code login').click();
  await visible(field(page, 'Mobile number'));
  await visible(field(page, 'Verification code'));
  await action(page, 'Password login').click();
  await visible(field(page, 'Account'));
  await visible(field(page, 'Password'));
});
```

## REQ-1.3.spec.ts

Source : `tests/REQ-1.3.spec.ts`

```typescript
// requirement: REQ-1.3
import { test, expect } from "@playwright/test";
import { field, button, action, checkbox, nav, visible, heading, alertText, openHome, installClock, openLogin, login } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.3: Authenticate by email', async ({ page }, testInfo) => {
  await openHome(page);
  await login(page, 'ctrip_user@example.com');
  await heading(page, 'Ctrip Travel');
  await visible(action(page, 'My account'));
  await expect(nav(page).getByRole('link', { name: 'Log in', exact: true })).toHaveCount(0);
});

test('REQ-1.3: Authenticate by username', async ({ page }, testInfo) => {
  await openHome(page);
  await login(page, 'ctrip_user');
  await heading(page, 'Ctrip Travel');
  await visible(action(page, 'My account'));
  await expect(nav(page).getByRole('link', { name: 'Log in', exact: true })).toHaveCount(0);
});

test('REQ-1.3: Authenticate by mobile', async ({ page }, testInfo) => {
  await openHome(page);
  await login(page, '13800000010');
  await heading(page, 'Ctrip Travel');
  await visible(action(page, 'My account'));
  await expect(nav(page).getByRole('link', { name: 'Log in', exact: true })).toHaveCount(0);
});

test('REQ-1.3: Reject missing account', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Account').fill('');
  await field(page, 'Password').fill('Travel1234');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Enter your account');
  await visible(field(page, 'Account'));
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.3: Reject missing password', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Account').fill('ctrip_user@example.com');
  await field(page, 'Password').fill('');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Enter your password');
  await visible(field(page, 'Account'));
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.3: Reject incorrect password', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Account').fill('ctrip_user@example.com');
  await field(page, 'Password').fill('WrongPass123');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Incorrect account or password');
  await visible(field(page, 'Account'));
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.3: Require legal acceptance', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Account').fill('ctrip_user@example.com');
  await field(page, 'Password').fill('Travel1234');
  await button(page, 'Log in').click();
  await alertText(page, 'Agree to terms first');
  await visible(field(page, 'Account'));
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.4.spec.ts

Source : `tests/REQ-1.4.spec.ts`

```typescript
// requirement: REQ-1.4
import { test, expect } from "@playwright/test";
import { field, button, action, checkbox, visible, heading, textVisible, alertText, openHome, installClock, smsLoginForm } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.4: Authenticate with sent code', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await textVisible(page, '+86');
  await field(page, 'Mobile number').fill('13800000011');
  await button(page, 'Send code').click();
  await visible(action(page, 'Resend code'));
  await field(page, 'Verification code').fill('123456');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await heading(page, 'Ctrip Travel');
  await visible(action(page, 'My account'));
});

test('REQ-1.4: Reject sending without mobile', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await button(page, 'Send code').click();
  await alertText(page, 'Enter your mobile number');
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.4: Reject empty verification code', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Mobile number').fill('13800000041');
  await button(page, 'Send code').click();
  await field(page, 'Verification code').fill('');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Enter your verification code');
  await visible(field(page, 'Mobile number'));
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.4: Reject incorrect verification code', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Mobile number').fill('13800000042');
  await button(page, 'Send code').click();
  await field(page, 'Verification code').fill('000000');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Incorrect verification code');
  await visible(field(page, 'Mobile number'));
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.4: Require SMS legal acceptance', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await expect(checkbox(page, 'Agree to terms')).not.toBeChecked();
  await field(page, 'Mobile number').fill('13800000043');
  await button(page, 'Send code').click();
  await field(page, 'Verification code').fill('123456');
  await button(page, 'Log in').click();
  await alertText(page, 'Agree to terms first');
  await visible(field(page, 'Mobile number'));
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.5.spec.ts

Source : `tests/REQ-1.5.spec.ts`

```typescript
// requirement: REQ-1.5
import { test, expect } from "@playwright/test";
import { field, button, action, dialog, nav, visible, heading, openHome, installClock, openLogin, login } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.5: Open registration agreement', async ({ page }, testInfo) => {
  await openHome(page);
  await nav(page).getByRole('link', { name: 'Register', exact: true }).click();
  await heading(page, 'Register');
  await visible(dialog(page, 'Registration agreement and privacy policy'));
  await visible(button(dialog(page, 'Registration agreement and privacy policy'), 'Agree and continue'));
  await visible(button(dialog(page, 'Registration agreement and privacy policy'), 'Decline'));
});

test('REQ-1.5: Accept from login registration entry', async ({ page }, testInfo) => {
  await openHome(page);
  await openLogin(page);
  await action(page, 'Free registration').click();
  await button(dialog(page, 'Registration agreement and privacy policy'), 'Agree and continue').click();
  await heading(page, 'Verify mobile number');
  await visible(field(page, 'Mobile number'));
  await visible(field(page, 'Verification code'));
});

test('REQ-1.5: Decline registration', async ({ page }, testInfo) => {
  await openHome(page);
  await nav(page).getByRole('link', { name: 'Register', exact: true }).click();
  await button(dialog(page, 'Registration agreement and privacy policy'), 'Decline').click();
  await heading(page, 'Ctrip Travel');
  await visible(nav(page).getByRole('link', { name: 'Log in', exact: true }));
  await expect(dialog(page, 'Registration agreement and privacy policy')).toHaveCount(0);
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.6.spec.ts

Source : `tests/REQ-1.6.spec.ts`

```typescript
// requirement: REQ-1.6
import { test, expect } from "@playwright/test";
import { field, visible, heading, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.6: Advance after mobile verification', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await heading(page, 'Set password');
  await visible(field(page, 'Password'));
  await visible(field(page, 'Confirm password'));
});
```

## REQ-1.7.spec.ts

Source : `tests/REQ-1.7.spec.ts`

```typescript
// requirement: REQ-1.7
import { test, expect } from "@playwright/test";
import { field, button, action, checkbox, visible, heading, alertText, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.7: Complete registration and authenticate created account', async ({ page }, testInfo) => {
  await openHome(page);
  const phone = registrationPhone(testInfo);
  await registerToPassword(page, phone);
  await field(page, 'Password').fill('Travel1234');
  await field(page, 'Confirm password').fill('Travel1234');
  await button(page, 'Complete registration').click();
  await visible(page.getByRole('status').filter({ hasText: 'Registration successful' }));
  await heading(page, 'Log in');
  await visible(field(page, 'Account'));
  await visible(field(page, 'Password'));
  await field(page, 'Account').fill(phone);
  await field(page, 'Password').fill('Travel1234');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await visible(action(page, 'My account'));
});

test('REQ-1.7: Reject mismatched passwords', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await field(page, 'Password').fill('Travel1234');
  await field(page, 'Confirm password').fill('Travel5678');
  await button(page, 'Complete registration').click();
  await alertText(page, 'Passwords do not match');
  await heading(page, 'Set password');
  await expect(action(page, 'My account')).toHaveCount(0);
});

test('REQ-1.7: Reject weak password', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await field(page, 'Password').fill('1234567');
  await field(page, 'Confirm password').fill('1234567');
  await button(page, 'Complete registration').click();
  await alertText(page, 'Password must contain letters and numbers and be at least 8 characters');
  await heading(page, 'Set password');
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.8.spec.ts

Source : `tests/REQ-1.8.spec.ts`

```typescript
// requirement: REQ-1.8
import { test, expect } from "@playwright/test";
import { action, openHome, installClock, loginOwner, signedOut } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.8: Log out and retain signed-out state', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'user');
  await action(page, 'My account').hover();
  await page.getByRole('menuitem', { name: 'Log out', exact: true }).click();
  await signedOut(page);
  await page.reload();
  await signedOut(page);
});
```

## REQ-1.9.spec.ts

Source : `tests/REQ-1.9.spec.ts`

```typescript
// requirement: REQ-1.9
import { test, expect } from "@playwright/test";
import { field, button, dialog, nav, heading, alertText, openHome, installClock, registrationPhone } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.9: Reject registration with an incorrect sent code', async ({ page }, testInfo) => {
  await openHome(page);
  await nav(page).getByRole('link', { name: 'Register', exact: true }).click();
  await button(dialog(page, 'Registration agreement and privacy policy'), 'Agree and continue').click();
  const phone = registrationPhone(testInfo);
  await field(page, 'Mobile number').fill(phone);
  await button(page, 'Send code').click();
  await field(page, 'Verification code').fill('000000');
  await button(page, 'Next, set password').click();
  await alertText(page, 'Incorrect verification code');
  await heading(page, 'Verify mobile number');
  await expect(page.getByRole('heading', { name: 'Set password', exact: true })).toHaveCount(0);
});
```

## REQ-1.10.spec.ts

Source : `tests/REQ-1.10.spec.ts`

```typescript
// requirement: REQ-1.10
import { test, expect } from "@playwright/test";
import { field, button, action, heading, alertText, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.10: Reject a letters-only registration password', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await field(page, 'Password').fill('abcdefgh');
  await field(page, 'Confirm password').fill('abcdefgh');
  await button(page, 'Complete registration').click();
  await alertText(page, 'Password must contain letters and numbers and be at least 8 characters');
  await heading(page, 'Set password');
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.11.spec.ts

Source : `tests/REQ-1.11.spec.ts`

```typescript
// requirement: REQ-1.11
import { test, expect } from "@playwright/test";
import { field, button, action, heading, alertText, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.11: Reject a numbers-only registration password', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await field(page, 'Password').fill('12345678');
  await field(page, 'Confirm password').fill('12345678');
  await button(page, 'Complete registration').click();
  await alertText(page, 'Password must contain letters and numbers and be at least 8 characters');
  await heading(page, 'Set password');
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.12.spec.ts

Source : `tests/REQ-1.12.spec.ts`

```typescript
// requirement: REQ-1.12
import { test, expect } from "@playwright/test";
import { field, button, action, checkbox, visible, heading, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.12: Accept an eight-character mixed registration password', async ({ page }, testInfo) => {
  await openHome(page);
  const phone = registrationPhone(testInfo);
  await registerToPassword(page, phone);
  await field(page, 'Password').fill('Abcd1234');
  await field(page, 'Confirm password').fill('Abcd1234');
  await button(page, 'Complete registration').click();
  await visible(page.getByRole('status').filter({ hasText: 'Registration successful' }));
  await heading(page, 'Log in');
  await field(page, 'Account').fill(phone);
  await field(page, 'Password').fill('Abcd1234');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await visible(action(page, 'My account'));
});
```

## REQ-1.13.spec.ts

Source : `tests/REQ-1.13.spec.ts`

```typescript
// requirement: REQ-1.13
import { test, expect } from "@playwright/test";
import { field, button, action, checkbox, visible, openHome, installClock, smsLoginForm } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.13: Require a sent code before SMS authentication', async ({ page }, testInfo) => {
  await openHome(page);
  await smsLoginForm(page);
  await field(page, 'Mobile number').fill('13800000011');
  await field(page, 'Verification code').fill('123456');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await visible(page.getByRole('alert'));
  await visible(field(page, 'Mobile number'));
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.14.spec.ts

Source : `tests/REQ-1.14.spec.ts`

```typescript
// requirement: REQ-1.14
import { test, expect } from "@playwright/test";
import { field, button, action, heading, alertText, openHome, installClock, registrationPhone, registerToPassword } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.14: Reject a short mixed registration password', async ({ page }, testInfo) => {
  await openHome(page);
  await registerToPassword(page, registrationPhone(testInfo));
  await field(page, 'Password').fill('Abcd123');
  await field(page, 'Confirm password').fill('Abcd123');
  await button(page, 'Complete registration').click();
  await alertText(page, 'Password must contain letters and numbers and be at least 8 characters');
  await heading(page, 'Set password');
  await expect(action(page, 'My account')).toHaveCount(0);
});
```

## REQ-1.15.spec.ts

Source : `tests/REQ-1.15.spec.ts`

```typescript
// requirement: REQ-1.15
import { test, expect } from "@playwright/test";
import { field, button, dialog, nav, heading, alertText, openHome, installClock, registrationPhone } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-1.15: Reject registration without a verification code', async ({ page }, testInfo) => {
  await openHome(page);
  await nav(page).getByRole('link', { name: 'Register', exact: true }).click();
  await button(dialog(page, 'Registration agreement and privacy policy'), 'Agree and continue').click();
  const phone = registrationPhone(testInfo);
  await field(page, 'Mobile number').fill(phone);
  await button(page, 'Send code').click();
  await field(page, 'Verification code').fill('');
  await button(page, 'Next, set password').click();
  await alertText(page, 'Enter your verification code');
  await heading(page, 'Verify mobile number');
  await expect(field(page, 'Mobile number')).toHaveValue(phone);
  await expect(page.getByRole('heading', { name: 'Set password', exact: true })).toHaveCount(0);
});
```

## REQ-2.1.spec.ts

Source : `tests/REQ-2.1.spec.ts`

```typescript
// requirement: REQ-2.1
import { test, expect } from "@playwright/test";
import { field, button, radio, visible, openHome, installClock } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.1: Switch one-way and round-trip modes', async ({ page }, testInfo) => {
  await openHome(page);
  await expect(radio(page, 'One way')).toBeChecked();
  await visible(button(page, 'Add return'));
  await expect(field(page, 'Return date')).toHaveCount(0);
  await radio(page, 'Round trip').check();
  await visible(field(page, 'Return date'));
  await radio(page, 'One way').check();
  await expect(field(page, 'Return date')).toHaveCount(0);
  await visible(button(page, 'Add return'));
  await visible(radio(page, 'Multi-city'));
});
```

## REQ-2.2.spec.ts

Source : `tests/REQ-2.2.spec.ts`

```typescript
// requirement: REQ-2.2
import { test, expect } from "@playwright/test";
import { field, button, dialog, tab, openHome, installClock } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.2: Exchange route cities', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Origin').fill('Chengdu');
  await field(page, 'Destination').fill('Guangzhou');
  await button(page, 'Swap cities').click();
  await expect(field(page, 'Origin')).toHaveValue('Guangzhou');
  await expect(field(page, 'Destination')).toHaveValue('Chengdu');
});

test('REQ-2.2: Choose a popular origin', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Origin').click();
  await expect(tab(dialog(page, 'City selection'), 'Popular')).toHaveAttribute('aria-selected', 'true');
  await button(dialog(page, 'City selection'), 'Chengdu').click();
  await expect(field(page, 'Origin')).toHaveValue('Chengdu (CTU)');
  await expect(dialog(page, 'City selection')).toHaveCount(0);
});

test('REQ-2.2: Choose destination by pinyin group', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Destination').click();
  await tab(dialog(page, 'City selection'), 'GHIJ').click();
  await button(dialog(page, 'City selection'), 'Guangzhou').click();
  await expect(field(page, 'Destination')).toHaveValue('Guangzhou (CAN)');
  await expect(dialog(page, 'City selection')).toHaveCount(0);
});
```

## REQ-2.3.spec.ts

Source : `tests/REQ-2.3.spec.ts`

```typescript
// requirement: REQ-2.3
import { test, expect } from "@playwright/test";
import { field, button, radio, visible, textVisible, openHome, installClock, chooseDate } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.3: Select a future departure with fare', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Departure date').click();
  await textVisible(page, '¥460');
  await button(page, '2026-07-21').click();
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-21');
  await expect(button(page, '2026-07-21')).not.toBeVisible();
});

test('REQ-2.3: Disable past departure dates', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Departure date').click();
  await visible(button(page, '2026-07-18'));
  await expect(button(page, '2026-07-18')).toBeDisabled();
});

test('REQ-2.3: Add a four-day return trip', async ({ page }, testInfo) => {
  await openHome(page);
  await chooseDate(page, 'Departure date', '2026-07-21');
  await button(page, 'Add return').click();
  await expect(radio(page, 'Round trip')).toBeChecked();
  await button(page, '2026-07-25').click();
  await expect(field(page, 'Return date')).toHaveValue('2026-07-25');
  await textVisible(page, '4 days');
});

test('REQ-2.3: Disable return before departure', async ({ page }, testInfo) => {
  await openHome(page);
  await chooseDate(page, 'Departure date', '2026-07-21');
  await button(page, 'Add return').click();
  await visible(button(page, '2026-07-20'));
  await expect(button(page, '2026-07-20')).toBeDisabled();
});
```

## REQ-2.4.spec.ts

Source : `tests/REQ-2.4.spec.ts`

```typescript
// requirement: REQ-2.4
import { test, expect } from "@playwright/test";
import { field, button, region, flight, visible, heading, textVisible, alertText, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.4: Show matching published flights', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await heading(page, 'Flight results');
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  for (const n of ['CZ3401', 'JD5162', 'MU5234']) await visible(flight(page, n));
  await expect(field(page, 'Origin')).toHaveValue('Chengdu');
  await expect(field(page, 'Destination')).toHaveValue('Guangzhou');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-21');
});

test('REQ-2.4: Reject identical cities', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Origin').fill('Chengdu');
  await field(page, 'Destination').fill('Chengdu');
  await button(page, 'Search flights').click();
  await alertText(page, 'Origin and destination cannot be the same');
  await visible(field(page, 'Origin'));
  await visible(button(page, 'Search flights'));
  await expect(page.getByRole('heading', { name: 'Flight results', exact: true })).toHaveCount(0);
});

test('REQ-2.4: Show empty route result', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page, 'Beihai', 'Mars City', '2026-07-23');
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(0);
  await textVisible(region(page, 'Flight list'), 'No flights found');
  await visible(button(region(page, 'Flight list'), 'Modify search'));
});
```

## REQ-2.5.spec.ts

Source : `tests/REQ-2.5.spec.ts`

```typescript
// requirement: REQ-2.5
import { test, expect } from "@playwright/test";
import { field, checkbox, heading, textVisible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.5: Search with children included', async ({ page }, testInfo) => {
  await openHome(page);
  await checkbox(page, 'Traveling with children').check();
  await searchFlights(page);
  await heading(page, 'Flight results');
  await textVisible(page, 'Children included');
});

test('REQ-2.5: Choose Economy preference', async ({ page }, testInfo) => {
  await openHome(page);
  await field(page, 'Cabin class').selectOption({ label: 'Economy' });
  await searchFlights(page);
  await expect(field(page, 'Cabin class').getByRole('option', { name: 'Economy', exact: true })).toHaveJSProperty('selected', true);
});
```

## REQ-2.6.spec.ts

Source : `tests/REQ-2.6.spec.ts`

```typescript
// requirement: REQ-2.6
import { test, expect } from "@playwright/test";
import { field, action, region, heading, openHome, installClock } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.6: Reuse anonymous route history', async ({ page }, testInfo) => {
  await openHome(page);
  await action(region(page, 'Search history'), 'Chengdu - Guangzhou').click();
  await heading(page, 'Flight results');
  await expect(field(page, 'Origin')).toHaveValue('Chengdu');
  await expect(field(page, 'Destination')).toHaveValue('Guangzhou');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-21');
});
```

## REQ-2.7.spec.ts

Source : `tests/REQ-2.7.spec.ts`

```typescript
// requirement: REQ-2.7
import { test, expect } from "@playwright/test";
import { field, button, region, flight, heading, textVisible, openHome, installClock, chooseDate, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.7: Refresh date and cabin on results', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await chooseDate(page, 'Departure date', '2026-07-22');
  await field(page, 'Cabin class').selectOption({ label: 'Economy' });
  await button(page, 'Update results').click();
  await heading(page, 'Flight results');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-22');
  await expect(field(page, 'Cabin class').getByRole('option', { name: 'Economy', exact: true })).toHaveJSProperty('selected', true);
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(1);
  await textVisible(flight(page, 'CZ3401'), '¥320');
});
```

## REQ-2.8.spec.ts

Source : `tests/REQ-2.8.spec.ts`

```typescript
// requirement: REQ-2.8
import { test, expect } from "@playwright/test";
import { field, button, region, dialog, flight, visible, textVisible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.8: Switch to nearby low-fare date', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await expect(button(region(page, 'Date bar'), '2026-07-22')).toContainText('¥320');
  await button(region(page, 'Date bar'), '2026-07-22').click();
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-22');
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(1);
  await textVisible(flight(page, 'CZ3401'), '¥320');
});

test('REQ-2.8: Open monthly fares', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(region(page, 'Date bar'), 'More dates').click();
  await visible(dialog(page, 'Monthly fares'));
  await expect(button(dialog(page, 'Monthly fares'), '2026-07-22')).toContainText('¥320');
});

test('REQ-2.8: View next week dates', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(region(page, 'Date bar'), 'Next week').click();
  await visible(button(region(page, 'Date bar'), '2026-07-28'));
});
```

## REQ-2.9.spec.ts

Source : `tests/REQ-2.9.spec.ts`

```typescript
// requirement: REQ-2.9
import { test, expect } from "@playwright/test";
import { field, region, checkbox, flight, visible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.9: Compose nonstop and airline filters', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  await checkbox(page, 'Nonstop only').check();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(2);
  await visible(flight(page, 'CZ3401'));
  await visible(flight(page, 'MU5234'));
  await expect(flight(page, 'JD5162')).toHaveCount(0);
  await field(page, 'Airline').selectOption({ label: 'China Southern' });
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(1);
  await visible(flight(page, 'CZ3401'));
});
```

## REQ-2.10.spec.ts

Source : `tests/REQ-2.10.spec.ts`

```typescript
// requirement: REQ-2.10
import { test, expect } from "@playwright/test";
import { button, region, openHome, installClock, searchFlights, flightOrder } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.10: Order by lowest price', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(page, 'Price: low to high').click();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  await expect.poll(() => flightOrder(page)).toEqual(["CZ3401", "JD5162", "MU5234"]);
});

test('REQ-2.10: Order by highest punctuality', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(page, 'On-time: high to low').click();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  await expect.poll(() => flightOrder(page)).toEqual(["CZ3401", "MU5234", "JD5162"]);
});

test('REQ-2.10: Order by earliest departure', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(page, 'Departure: earliest first').click();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  await expect.poll(() => flightOrder(page)).toEqual(["MU5234", "JD5162", "CZ3401"]);
});
```

## REQ-2.11.spec.ts

Source : `tests/REQ-2.11.spec.ts`

```typescript
// requirement: REQ-2.11
import { test, expect } from "@playwright/test";
import { button, region, flight, visible, textVisible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.11: Expand and collapse the selected flight fare', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await button(flight(page, 'JD5162'), 'Show fares').click();
  await visible(region(flight(page, 'JD5162'), 'Fare options'));
  await visible(flight(page, 'JD5162').getByRole('group', { name: 'Economy fare', exact: true }));
  await textVisible(region(flight(page, 'JD5162'), 'Fare options'), 'Refund and change rules');
  await button(flight(page, 'JD5162'), 'Hide fares').click();
  await expect(region(flight(page, 'JD5162'), 'Fare options')).not.toBeVisible();
  await visible(button(flight(page, 'JD5162'), 'Show fares'));
});
```

## REQ-2.12.spec.ts

Source : `tests/REQ-2.12.spec.ts`

```typescript
// requirement: REQ-2.12
import { test, expect } from "@playwright/test";
import { flight, heading, textVisible, openHome, installClock, openBooking, total } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.12: Book JD5162 Economy fare', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await heading(page, 'Book flight');
  await textVisible(page, 'JD5162');
  for (const value of ['Chengdu', 'Guangzhou', '2026-07-21']) {
    await expect.poll(() => page.getByText(value, { exact: false }).filter({ visible: true }).count()).toBeGreaterThan(0);
  }
  await total(page, 530);
});
```

## REQ-2.13.spec.ts

Source : `tests/REQ-2.13.spec.ts`

```typescript
// requirement: REQ-2.13
import { test, expect } from "@playwright/test";
import { field, button, region, visible, heading, textVisible, openHome, installClock, chooseDate, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.13: Change route criteria on flight results', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await field(page, 'Origin').fill('Beihai');
  await field(page, 'Destination').fill('Mars City');
  await chooseDate(page, 'Departure date', '2026-07-23');
  await button(page, 'Update results').click();
  await heading(page, 'Flight results');
  await expect(field(page, 'Origin')).toHaveValue('Beihai');
  await expect(field(page, 'Destination')).toHaveValue('Mars City');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-23');
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(0);
  await textVisible(region(page, 'Flight list'), 'No flights found');
  await visible(button(region(page, 'Flight list'), 'Modify search'));
});
```

## REQ-2.14.spec.ts

Source : `tests/REQ-2.14.spec.ts`

```typescript
// requirement: REQ-2.14
import { test, expect } from "@playwright/test";
import { field, button, region, flight, visible, heading, openHome, installClock, chooseDate, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.14: Recover from an empty flight search', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page, 'Beihai', 'Mars City', '2026-07-23');
  await button(region(page, 'Flight list'), 'Modify search').click();
  await field(page, 'Origin').fill('Chengdu');
  await field(page, 'Destination').fill('Guangzhou');
  await chooseDate(page, 'Departure date', '2026-07-21');
  const search = button(page, 'Search flights').filter({ visible: true }).or(button(page, 'Update results').filter({ visible: true }));
  await search.click();
  await heading(page, 'Flight results');
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  for (const number of ['CZ3401', 'JD5162', 'MU5234']) await visible(flight(page, number));
});
```

## REQ-2.15.spec.ts

Source : `tests/REQ-2.15.spec.ts`

```typescript
// requirement: REQ-2.15
import { test, expect } from "@playwright/test";
import { field, region, checkbox, flight, visible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.15: Restore flights after removing nonstop filter', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await checkbox(page, 'Nonstop only').check();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(2);
  await checkbox(page, 'Nonstop only').uncheck();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(3);
  for (const number of ['CZ3401', 'JD5162', 'MU5234']) await visible(flight(page, number));
  await expect(field(page, 'Origin')).toHaveValue('Chengdu');
  await expect(field(page, 'Destination')).toHaveValue('Guangzhou');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-21');
});
```

## REQ-2.16.spec.ts

Source : `tests/REQ-2.16.spec.ts`

```typescript
// requirement: REQ-2.16
import { test, expect } from "@playwright/test";
import { field, region, checkbox, flight, visible, openHome, installClock, searchFlights } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-2.16: Remove airline filter while keeping nonstop preference', async ({ page }, testInfo) => {
  await openHome(page);
  await searchFlights(page);
  await checkbox(page, 'Nonstop only').check();
  await field(page, 'Airline').selectOption({ label: 'China Southern' });
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(1);
  await field(page, 'Airline').selectOption({ label: 'All airlines' });
  await expect(checkbox(page, 'Nonstop only')).toBeChecked();
  await expect(region(page, 'Flight list').getByRole('listitem')).toHaveCount(2);
  await visible(flight(page, 'CZ3401'));
  await visible(flight(page, 'MU5234'));
  await expect(flight(page, 'JD5162')).toHaveCount(0);
});
```

## REQ-3.1.spec.ts

Source : `tests/REQ-3.1.spec.ts`

```typescript
// requirement: REQ-3.1
import { test, expect } from "@playwright/test";
import { button, region, textVisible, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.1: Expand airline travel reminders', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await button(region(page, 'Travel reminders'), 'Show reminder details').click();
  await textVisible(region(page, 'Travel reminders'), 'Power banks');
  await textVisible(region(page, 'Travel reminders'), 'Baggage allowance');
});
```

## REQ-3.2.spec.ts

Source : `tests/REQ-3.2.spec.ts`

```typescript
// requirement: REQ-3.2
import { test, expect } from "@playwright/test";
import { region, checkbox, record, records, visible, textVisible, total, openHome, installClock, loginOwner, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.2: Fill two passengers with corresponding total', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'user');
  await openBooking(page);
  await textVisible(region(page, 'Fee breakdown'), 'Passengers: 1');
  await total(page, 530);
  await checkbox(region(page, 'Frequent passengers'), 'Zhang San').check();
  await checkbox(region(page, 'Frequent passengers'), 'Li Si').check();
  await expect(records(region(page, 'Selected passengers'))).toHaveCount(2);
  await visible(record(region(page, 'Selected passengers'), 'Zhang San'));
  await visible(record(region(page, 'Selected passengers'), 'Li Si'));
  await textVisible(region(page, 'Fee breakdown'), 'Passengers: 2');
  await total(page, 1060);
});
```

## REQ-3.3.spec.ts

Source : `tests/REQ-3.3.spec.ts`

```typescript
// requirement: REQ-3.3
import { test, expect } from "@playwright/test";
import { field, region, alertText, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.3: Accept checksum-valid passenger identity', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await field(region(page, 'Passenger details'), 'Full name').fill('Wang Wu');
  await field(region(page, 'Passenger details'), 'ID number').fill('110101199001011237');
  await field(page, 'Contact mobile').focus();
  await expect(field(region(page, 'Passenger details'), 'ID number')).toHaveValue('110101199001011237');
  await expect(region(page, 'Passenger details').getByRole('alert')).not.toBeVisible();
});

test('REQ-3.3: Reject invalid passenger identity', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await field(region(page, 'Passenger details'), 'Full name').fill('Wang Wu');
  await field(region(page, 'Passenger details'), 'ID number').fill('123');
  await field(page, 'Contact mobile').focus();
  await alertText(region(page, 'Passenger details'), 'Enter a valid ID number');
});
```

## REQ-3.4.spec.ts

Source : `tests/REQ-3.4.spec.ts`

```typescript
// requirement: REQ-3.4
import { test, expect } from "@playwright/test";
import { field, button, dialog, visible, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.4: Open booking passenger dialog', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await button(page, 'Add passenger').click();
  await visible(dialog(page, 'Add passenger'));
  await visible(field(dialog(page, 'Add passenger'), 'Full name'));
  await visible(field(dialog(page, 'Add passenger'), 'ID number'));
});
```

## REQ-3.5.spec.ts

Source : `tests/REQ-3.5.spec.ts`

```typescript
// requirement: REQ-3.5
import { test, expect } from "@playwright/test";
import { field, region, openHome, installClock, loginOwner, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.5: Replace prefilled contact mobile', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'user');
  await openBooking(page);
  await expect(field(page, 'Contact mobile')).toHaveValue('13800000010');
  await field(page, 'Contact mobile').fill('13800000014');
  await field(region(page, 'Passenger details'), 'Full name').focus();
  await expect(field(page, 'Contact mobile')).toHaveValue('13800000014');
  await expect(region(page, 'Contact information').getByRole('alert')).not.toBeVisible();
});
```

## REQ-3.6.spec.ts

Source : `tests/REQ-3.6.spec.ts`

```typescript
// requirement: REQ-3.6
import { test, expect } from "@playwright/test";
import { field, button, region, dialog, checkbox, textVisible, total, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.6: Add combo insurance', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await total(page, 530);
  await checkbox(region(page, 'Trip protection'), 'Combo insurance').check();
  await expect(checkbox(region(page, 'Trip protection'), 'Combo insurance')).toBeChecked();
  await textVisible(region(page, 'Fee breakdown'), 'Combo insurance: ¥40');
  await total(page, 570);
});

test('REQ-3.6: Read insurance coverage and claims', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await button(region(page, 'Trip protection'), 'Insurance terms').click();
  await textVisible(dialog(page, 'Insurance terms'), 'Flight delay coverage');
  await textVisible(dialog(page, 'Insurance terms'), 'Coverage limit: ¥1000');
  await textVisible(dialog(page, 'Insurance terms'), 'How to claim');
});

test('REQ-3.6: Read free checked baggage', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await textVisible(region(page, 'Baggage allowance'), 'Free checked baggage: 20 kg');
});

test('REQ-3.6: Purchase extra checked baggage', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await total(page, 530);
  await checkbox(region(page, 'Baggage allowance'), 'Extra 10 kg').check();
  await textVisible(region(page, 'Baggage allowance'), 'Checked baggage: 30 kg');
  await textVisible(region(page, 'Fee breakdown'), 'Extra 10 kg: ¥60');
  await total(page, 590);
});

test('REQ-3.6: Reserve airport drop-off', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await total(page, 530);
  await field(region(page, 'Airport transfer'), 'Pickup address').fill('No. 1 Tianfu Avenue, Chengdu');
  await checkbox(region(page, 'Airport transfer'), 'Airport drop-off').check();
  await textVisible(region(page, 'Airport transfer'), 'Estimated fare: ¥42');
  await textVisible(region(page, 'Fee breakdown'), 'Airport drop-off: ¥42');
  await total(page, 572);
});

test('REQ-3.6: Purchase airport lounge', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await total(page, 530);
  await checkbox(region(page, 'Airport services'), 'Tianfu T2 lounge').check();
  await expect(checkbox(region(page, 'Airport services'), 'Tianfu T2 lounge')).toBeChecked();
  await textVisible(region(page, 'Fee breakdown'), 'Tianfu T2 lounge: ¥80');
  await total(page, 610);
});
```

## REQ-3.7.spec.ts

Source : `tests/REQ-3.7.spec.ts`

```typescript
// requirement: REQ-3.7
import { test, expect } from "@playwright/test";
import { button, region, checkbox, textVisible, total, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.7: Compose optional fee details', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await total(page, 530);
  await checkbox(page, 'Combo insurance').check();
  await checkbox(page, 'Extra 10 kg').check();
  await button(page, 'Fee details').click();
  await total(page, 630);
  await textVisible(region(page, 'Fee details'), 'Combo insurance: ¥40');
  await textVisible(region(page, 'Fee details'), 'Extra 10 kg: ¥60');
});

test('REQ-3.7: Remove only the deselected optional fee', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await checkbox(page, 'Combo insurance').check();
  await checkbox(page, 'Extra 10 kg').check();
  await total(page, 630);
  await checkbox(page, 'Combo insurance').uncheck();
  await button(page, 'Fee details').click();
  await total(page, 590);
  await textVisible(region(page, 'Fee details'), 'Extra 10 kg: ¥60');
  await expect(region(page, 'Fee details').getByText('Combo insurance: ¥40', { exact: true })).toHaveCount(0);
});
```

## REQ-3.8.spec.ts

Source : `tests/REQ-3.8.spec.ts`

```typescript
// requirement: REQ-3.8
import { test, expect } from "@playwright/test";
import { visible, heading, textVisible, openHome, installClock, openBooking, submitBooking, countdownSeconds } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.8: Submit a valid unpaid booking', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await submitBooking(page);
  await heading(page, 'Payment');
  await visible(page.getByRole('timer', { name: 'Time remaining', exact: true }));
  expect(await countdownSeconds(page.getByRole('timer', { name: 'Time remaining', exact: true }))).toBeGreaterThan(0);
  await textVisible(page, 'Unpaid orders are cancelled when the timer expires');
});
```

## REQ-3.9.spec.ts

Source : `tests/REQ-3.9.spec.ts`

```typescript
// requirement: REQ-3.9
import { test, expect } from "@playwright/test";
import { button, radio, visible, textVisible, openHome, installClock, openBooking, submitBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.9: Pay with simulated Alipay', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await submitBooking(page);
  await radio(page, 'Alipay').check();
  await button(page, 'Pay now').click();
  await visible(page.getByRole('status').filter({ hasText: 'Payment successful' }));
  await textVisible(page, 'JD5162');
});
```

## REQ-3.10.spec.ts

Source : `tests/REQ-3.10.spec.ts`

```typescript
// requirement: REQ-3.10
import { test, expect } from "@playwright/test";
import { region, checkbox, record, records, visible, textVisible, total, openHome, installClock, loginOwner, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.10: Remove one selected frequent passenger', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'user');
  await openBooking(page);
  await checkbox(region(page, 'Frequent passengers'), 'Zhang San').check();
  await checkbox(region(page, 'Frequent passengers'), 'Li Si').check();
  await total(page, 1060);
  await checkbox(region(page, 'Frequent passengers'), 'Li Si').uncheck();
  await expect(records(region(page, 'Selected passengers'))).toHaveCount(1);
  await visible(record(region(page, 'Selected passengers'), 'Zhang San'));
  await expect(record(region(page, 'Selected passengers'), 'Li Si')).toHaveCount(0);
  await textVisible(region(page, 'Fee breakdown'), 'Passengers: 1');
  await total(page, 530);
});
```

## REQ-3.11.spec.ts

Source : `tests/REQ-3.11.spec.ts`

```typescript
// requirement: REQ-3.11
import { test, expect } from "@playwright/test";
import { field, button, region, checkbox, flight, heading, alertText, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.11: Reject order submission with an invalid passenger ID', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await field(region(page, 'Passenger details'), 'Full name').fill('Wang Wu');
  await field(region(page, 'Passenger details'), 'ID number').fill('123');
  await field(page, 'Contact mobile').fill('13800000014');
  await checkbox(page, 'Agree to booking terms').check();
  await button(page, 'Submit order').click();
  await alertText(region(page, 'Passenger details'), 'Enter a valid ID number');
  await heading(page, 'Book flight');
  await expect(page.getByRole('heading', { name: 'Payment', exact: true })).toHaveCount(0);
});
```

## REQ-3.12.spec.ts

Source : `tests/REQ-3.12.spec.ts`

```typescript
// requirement: REQ-3.12
import { test, expect } from "@playwright/test";
import { field, button, region, checkbox, flight, visible, heading, openHome, installClock, openBooking, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.12: Require booking terms before order submission', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await field(region(page, 'Passenger details'), 'Full name').fill('Wang Wu');
  await field(region(page, 'Passenger details'), 'ID number').fill(IDS[0]);
  await field(page, 'Contact mobile').fill('13800000014');
  await expect(checkbox(page, 'Agree to booking terms')).not.toBeChecked();
  await button(page, 'Submit order').click();
  await visible(page.getByRole('alert'));
  await heading(page, 'Book flight');
  await expect(page.getByRole('heading', { name: 'Payment', exact: true })).toHaveCount(0);
});
```

## REQ-3.13.spec.ts

Source : `tests/REQ-3.13.spec.ts`

```typescript
// requirement: REQ-3.13
import { test, expect } from "@playwright/test";
import { button, region, checkbox, textVisible, total, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.13: Remove purchased extra baggage', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await checkbox(region(page, 'Baggage allowance'), 'Extra 10 kg').check();
  await total(page, 590);
  await textVisible(region(page, 'Baggage allowance'), 'Checked baggage: 30 kg');
  await checkbox(region(page, 'Baggage allowance'), 'Extra 10 kg').uncheck();
  await expect(checkbox(region(page, 'Baggage allowance'), 'Extra 10 kg')).not.toBeChecked();
  await total(page, 530);
  await button(page, 'Fee details').click();
  await expect(region(page, 'Fee details').getByText('Extra 10 kg: ¥60', { exact: true })).toHaveCount(0);
  await textVisible(region(page, 'Baggage allowance'), 'Free checked baggage: 20 kg');
  await expect(region(page, 'Baggage allowance').getByText('Checked baggage: 30 kg', { exact: true })).not.toBeVisible();
});
```

## REQ-3.14.spec.ts

Source : `tests/REQ-3.14.spec.ts`

```typescript
// requirement: REQ-3.14
import { test, expect } from "@playwright/test";
import { field, button, region, checkbox, total, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.14: Remove airport drop-off reservation', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await field(region(page, 'Airport transfer'), 'Pickup address').fill('No. 1 Tianfu Avenue, Chengdu');
  await checkbox(region(page, 'Airport transfer'), 'Airport drop-off').check();
  await total(page, 572);
  await checkbox(region(page, 'Airport transfer'), 'Airport drop-off').uncheck();
  await expect(checkbox(region(page, 'Airport transfer'), 'Airport drop-off')).not.toBeChecked();
  await total(page, 530);
  await button(page, 'Fee details').click();
  await expect(region(page, 'Fee details').getByText('Airport drop-off: ¥42', { exact: true })).toHaveCount(0);
});
```

## REQ-3.15.spec.ts

Source : `tests/REQ-3.15.spec.ts`

```typescript
// requirement: REQ-3.15
import { test, expect } from "@playwright/test";
import { button, region, checkbox, total, openHome, installClock, openBooking } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-3.15: Remove airport lounge service', async ({ page }, testInfo) => {
  await openHome(page);
  await openBooking(page);
  await checkbox(region(page, 'Airport services'), 'Tianfu T2 lounge').check();
  await total(page, 610);
  await checkbox(region(page, 'Airport services'), 'Tianfu T2 lounge').uncheck();
  await expect(checkbox(region(page, 'Airport services'), 'Tianfu T2 lounge')).not.toBeChecked();
  await total(page, 530);
  await button(page, 'Fee details').click();
  await expect(region(page, 'Fee details').getByText('Tianfu T2 lounge: ¥80', { exact: true })).toHaveCount(0);
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
// requirement: REQ-4.1
import { test, expect } from "@playwright/test";
import { button, region, visible, heading, openHome, installClock, loginOwner } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.1: Open orders from account menu', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'order_read');
  await button(page, 'My account').click();
  await visible(page.getByRole('menu').filter({ has: page.getByRole('link', { name: 'Orders', exact: true }) }));
  await page.getByRole('link', { name: 'Orders', exact: true }).click();
  await heading(page, 'Orders');
  await visible(region(page, 'Order list'));
});
```

## REQ-4.2.spec.ts

Source : `tests/REQ-4.2.spec.ts`

```typescript
// requirement: REQ-4.2
import { test, expect } from "@playwright/test";
import { button, region, tab, record, records, visible, textVisible, openHome, installClock, openOrders } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.2: Filter pending payment', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'order_read');
  await tab(page, 'Pending payment').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Order list'), 'CTRIP20260721001'), 'Pending payment');
  await expect(record(region(page, 'Order list'), 'CTRIP20260722002')).toHaveCount(0);
  await expect(record(region(page, 'Order list'), 'CTRIP20260718003')).toHaveCount(0);
  await visible(button(record(region(page, 'Order list'), 'CTRIP20260721001'), 'Pay now'));
});

test('REQ-4.2: Filter not traveled', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'order_read');
  await tab(page, 'Not traveled').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Order list'), 'CTRIP20260722002'), 'Not traveled');
  await expect(record(region(page, 'Order list'), 'CTRIP20260721001')).toHaveCount(0);
  await expect(record(region(page, 'Order list'), 'CTRIP20260718003')).toHaveCount(0);
});

test('REQ-4.2: Filter pending review', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'order_read');
  await tab(page, 'Pending review').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Order list'), 'CTRIP20260718003'), 'Pending review');
  await expect(record(region(page, 'Order list'), 'CTRIP20260721001')).toHaveCount(0);
  await expect(record(region(page, 'Order list'), 'CTRIP20260722002')).toHaveCount(0);
});

test('REQ-4.2: Show all account orders', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'order_read');
  await tab(page, 'All orders').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(3);
  for (const [id, flightNo, totalText] of [['CTRIP20260721001', 'JD5162', '¥530'], ['CTRIP20260722002', 'CZ3401', '¥390'], ['CTRIP20260718003', 'MU5234', '¥650']]) {
   await textVisible(record(region(page, 'Order list'), id), flightNo);
   await textVisible(record(region(page, 'Order list'), id), totalText);
   const status = id === 'CTRIP20260721001' ? 'Pending payment' : id === 'CTRIP20260722002' ? 'Not traveled' : 'Pending review';
  }
});
```

## REQ-4.3.spec.ts

Source : `tests/REQ-4.3.spec.ts`

```typescript
// requirement: REQ-4.3
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, textVisible, openHome, installClock, openOrders } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.3: Find exact order number', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'order_read');
  await field(page, 'Order number').fill('CTRIP20260721001');
  await button(page, 'Search orders').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Order list'), 'CTRIP20260721001'), 'JD5162');
  await expect(record(region(page, 'Order list'), 'CTRIP20260722002')).toHaveCount(0);
  await expect(record(region(page, 'Order list'), 'CTRIP20260718003')).toHaveCount(0);
});
```

## REQ-4.4.spec.ts

Source : `tests/REQ-4.4.spec.ts`

```typescript
// requirement: REQ-4.4
import { test, expect } from "@playwright/test";
import { button, region, visible, heading, textVisible, openHome, installClock, openOrderDetails, countdownSeconds } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.4: Inspect unpaid itinerary and payment countdown', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrderDetails(page, 'order_read', 'CTRIP20260721001');
  await heading(page, 'Order details');
  await textVisible(page, 'CTRIP20260721001');
  await textVisible(page, 'JD5162');
  await textVisible(page, 'Chengdu to Guangzhou');
  await visible(button(region(page, 'Flight itinerary'), 'Refund and change rules'));
  await textVisible(region(page, 'Payment status'), 'Pending payment');
  await textVisible(region(page, 'Payment status'), 'Unpaid orders are cancelled when the timer expires');
  await visible(button(region(page, 'Payment status'), 'Pay now'));
  await visible(button(region(page, 'Payment status'), 'Cancel order'));
  const timer = region(page, 'Payment status').getByRole('timer', { name: 'Time remaining', exact: true });
  await visible(timer);
  const before = await countdownSeconds(timer);
  expect(before).toBeGreaterThan(0);
  await page.clock.runFor(1100);
  await expect.poll(() => countdownSeconds(timer)).toBeLessThan(before);
});

test('REQ-4.4: Read refund and change conditions', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrderDetails(page, 'order_read', 'CTRIP20260721001');
  await button(region(page, 'Flight itinerary'), 'Refund and change rules').click();
  await textVisible(region(page, 'Flight itinerary'), 'Refund fee: ¥100');
  await textVisible(region(page, 'Flight itinerary'), 'Changes allowed before departure');
});
```

## REQ-4.5.spec.ts

Source : `tests/REQ-4.5.spec.ts`

```typescript
// requirement: REQ-4.5
import { test, expect } from "@playwright/test";
import { button, region, dialog, textVisible, openHome, installClock, openOrderDetails } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.5: Confirm unpaid order cancellation', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrderDetails(page, 'order_cancel', 'CTRIP20260721004');
  await textVisible(region(page, 'Payment status'), 'Pending payment');
  await button(region(page, 'Payment status'), 'Cancel order').click();
  await button(dialog(page, 'Cancel order'), 'Confirm cancellation').click();
  await textVisible(page, 'CTRIP20260721004');
  await textVisible(region(page, 'Payment status'), 'Closed');
  await page.reload();
  await textVisible(page, 'CTRIP20260721004');
  await textVisible(region(page, 'Payment status'), 'Closed');
});
```

## REQ-4.6.spec.ts

Source : `tests/REQ-4.6.spec.ts`

```typescript
// requirement: REQ-4.6
import { test, expect } from "@playwright/test";
import { button, region, dialog, visible, textVisible, openHome, installClock, openOrderDetails } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.6: Keep an unpaid order when cancellation is declined', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrderDetails(page, 'order_read', 'CTRIP20260721001');
  await button(region(page, 'Payment status'), 'Cancel order').click();
  await button(dialog(page, 'Cancel order'), 'Keep order').click();
  await expect(dialog(page, 'Cancel order')).toHaveCount(0);
  await textVisible(page, 'CTRIP20260721001');
  await textVisible(region(page, 'Payment status'), 'Pending payment');
  await visible(button(region(page, 'Payment status'), 'Pay now'));
});
```

## REQ-4.7.spec.ts

Source : `tests/REQ-4.7.spec.ts`

```typescript
// requirement: REQ-4.7
import { test, expect } from "@playwright/test";
import { region, tab, record, records, openHome, installClock, openOrders } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-4.7: Keep order lists scoped to the current account', async ({ page }, testInfo) => {
  await openHome(page);
  await openOrders(page, 'profile_read');
  await tab(page, 'All orders').click();
  await expect(records(region(page, 'Order list'))).toHaveCount(0);
  for (const number of ['CTRIP20260721001', 'CTRIP20260722002', 'CTRIP20260718003', 'CTRIP20260721004']) await expect(record(region(page, 'Order list'), number)).toHaveCount(0);
});
```

## REQ-5.1.spec.ts

Source : `tests/REQ-5.1.spec.ts`

```typescript
// requirement: REQ-5.1
import { test, expect } from "@playwright/test";
import { button, visible, heading, openHome, installClock, loginOwner, openPersonal } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.1: Open personal center', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'personal_read');
  await button(page, 'My account').click();
  await visible(page.getByRole('menu').filter({ has: page.getByRole('link', { name: 'Personal center', exact: true }) }));
  await page.getByRole('link', { name: 'Personal center', exact: true }).click();
  await heading(page, 'Personal center');
  await visible(button(page, 'Common information'));
});

test('REQ-5.1: Expand and collapse reusable information navigation', async ({ page }, testInfo) => {
  await openHome(page);
  await openPersonal(page, 'personal_read');
  await button(page, 'Common information').click();
  for (const name of ['Travelers', 'Contacts', 'Invoice titles', 'Addresses']) await visible(page.getByRole('link', { name, exact: true }));
  await button(page, 'Common information').click();
  for (const name of ['Travelers', 'Contacts', 'Invoice titles', 'Addresses']) await expect(page.getByRole('link', { name, exact: true })).not.toBeVisible();
});
```

## REQ-5.2.spec.ts

Source : `tests/REQ-5.2.spec.ts`

```typescript
// requirement: REQ-5.2
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, visible, textVisible, openHome, installClock, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.2: Find matching traveler', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'personal_read', 'Travelers');
  await field(page, 'Traveler name').fill('Li Si');
  await button(page, 'Search travelers').click();
  await expect(records(region(page, 'Traveler list'))).toHaveCount(1);
  await visible(record(region(page, 'Traveler list'), 'Li Si'));
});

test('REQ-5.2: Show traveler search empty state', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'personal_read', 'Travelers');
  await field(page, 'Traveler name').fill('Nobody Example');
  await button(page, 'Search travelers').click();
  await expect(records(region(page, 'Traveler list'))).toHaveCount(0);
  await textVisible(region(page, 'Traveler list'), 'No travelers found');
});
```

## REQ-5.3.spec.ts

Source : `tests/REQ-5.3.spec.ts`

```typescript
// requirement: REQ-5.3
import { test, expect } from "@playwright/test";
import { button, region, record, records, visible, textVisible, alertText, openHome, installClock, isolatedName, openCommon, createTraveler, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.3: Save traveler and retain masked identity', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_create', 'Travelers');
  const name = isolatedName('Wang Wu', testInfo);
  await createTraveler(page, name, IDS[0]);
  await expect(records(region(page, 'Traveler list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Traveler list'), name), '110101********1237');
  await page.reload();
  await textVisible(record(region(page, 'Traveler list'), name), '110101********1237');
});

test('REQ-5.3: Reject traveler without full name', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_create', 'Travelers');
  const before = await records(region(page, 'Traveler list')).count();
  await button(page, 'Add traveler').click();
  await button(region(page, 'Add traveler'), 'Save traveler').click();
  await alertText(region(page, 'Add traveler'), 'Enter a full name');
  await visible(region(page, 'Add traveler'));
  await expect(records(region(page, 'Traveler list'))).toHaveCount(before);
});
```

## REQ-5.4.spec.ts

Source : `tests/REQ-5.4.spec.ts`

```typescript
// requirement: REQ-5.4
import { test, expect } from "@playwright/test";
import { region, record, records, textVisible, openHome, installClock, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.4: Read recipient and delivery location', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'personal_read', 'Addresses');
  await expect(records(region(page, 'Address list'))).toHaveCount(1);
  for (const value of ['Shanghai', 'Pudong New Area', 'No. 100 Century Avenue']) await textVisible(record(region(page, 'Address list'), 'Zhang San'), value);
});
```

## REQ-5.5.spec.ts

Source : `tests/REQ-5.5.spec.ts`

```typescript
// requirement: REQ-5.5
import { test, expect } from "@playwright/test";
import { region, record, records, visible, textVisible, openHome, installClock, isolatedName, openCommon, createAddress } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.5: Save recipient delivery address', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'address_create', 'Addresses');
  const name = isolatedName('Wang Wu', testInfo);
  await createAddress(page, name);
  await expect(records(region(page, 'Address list'))).toHaveCount(1);
  for (const value of ['Shanghai', 'Pudong New Area', 'No. 100 Century Avenue']) await textVisible(record(region(page, 'Address list'), name), value);
  await page.reload();
  await visible(record(region(page, 'Address list'), name));
});
```

## REQ-5.6.spec.ts

Source : `tests/REQ-5.6.spec.ts`

```typescript
// requirement: REQ-5.6
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, visible, openHome, installClock, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.6: Search a saved contact by name', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'contact_search', 'Contacts');
  await field(page, 'Contact name').fill('Zhang San');
  await button(page, 'Search contacts').click();
  await expect(records(region(page, 'Contact list'))).toHaveCount(1);
  await visible(record(region(page, 'Contact list'), 'Zhang San'));
});
```

## REQ-5.7.spec.ts

Source : `tests/REQ-5.7.spec.ts`

```typescript
// requirement: REQ-5.7
import { test, expect } from "@playwright/test";
import { region, record, records, textVisible, openHome, installClock, isolatedName, openCommon, createContact } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.7: Save contact with default designation', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'contact_create', 'Contacts');
  const name = isolatedName('Wang Wu', testInfo);
  await createContact(page, name);
  await expect(records(region(page, 'Contact list'))).toHaveCount(1);
  for (const value of ['13800000017', 'wang.wu@example.com', 'Default']) await textVisible(record(region(page, 'Contact list'), name), value);
  await page.reload();
  await textVisible(record(region(page, 'Contact list'), name), 'Default');
});
```

## REQ-5.8.spec.ts

Source : `tests/REQ-5.8.spec.ts`

```typescript
// requirement: REQ-5.8
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, textVisible, openHome, installClock, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.8: Find company title by keyword', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_search', 'Invoice titles');
  await field(page, 'Search invoice titles').fill('Shanghai Example');
  await button(page, 'Search').click();
  await expect(records(region(page, 'Invoice title list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Invoice title list'), 'Shanghai Example Technology Co., Ltd.'), '91310000123456789A');
});
```

## REQ-5.9.spec.ts

Source : `tests/REQ-5.9.spec.ts`

```typescript
// requirement: REQ-5.9
import { test, expect } from "@playwright/test";
import { field, button, region, checkbox, record, records, visible, textVisible, openHome, installClock, isolatedName, openCommon, createInvoice } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.9: Save company title and taxpayer identity', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_create', 'Invoice titles');
  const name = isolatedName('Shanghai Create Technology Co., Ltd.', testInfo);
  await createInvoice(page, name, '91310000123456789B');
  await expect(records(region(page, 'Invoice title list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Invoice title list'), name), '91310000123456789B');
  await page.reload();
  await textVisible(record(region(page, 'Invoice title list'), name), '91310000123456789B');
});

test('REQ-5.9: Reveal special VAT fields', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_vat', 'Invoice titles');
  await button(page, 'Add invoice title').click();
  await checkbox(region(page, 'Add invoice title'), 'Special VAT invoice').check();
  for (const name of ['Registered address', 'Registered phone', 'Bank name', 'Bank account']) await visible(field(region(page, 'Add invoice title'), name));
});

test('REQ-5.9: Require company taxpayer ID', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_create', 'Invoice titles');
  const before = await records(region(page, 'Invoice title list')).count();
  const name = isolatedName('Missing tax ID', testInfo);
  await button(page, 'Add invoice title').click();
  await field(region(page, 'Add invoice title'), 'Type').selectOption({ label: 'Company' });
  await field(region(page, 'Add invoice title'), 'Invoice title').fill(name);
  await button(region(page, 'Add invoice title'), 'Save').click();
  await visible(region(page, 'Add invoice title'));
  await expect(records(region(page, 'Invoice title list'))).toHaveCount(before);
  await expect(record(region(page, 'Invoice title list'), name)).toHaveCount(0);
});
```

## REQ-5.10.spec.ts

Source : `tests/REQ-5.10.spec.ts`

```typescript
// requirement: REQ-5.10
import { test, expect } from "@playwright/test";
import { button, region, dialog, checkbox, record, records, visible, openHome, installClock, isolatedName, openCommon, createTraveler, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.10: Delete one traveler after confirmation', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_delete', 'Travelers');
  const target = isolatedName('Traveler Delete A', testInfo);
  const keep = isolatedName('Traveler Keep A', testInfo);
  await createTraveler(page, target, IDS[0]);
  await createTraveler(page, keep, IDS[1]);
  await visible(record(region(page, 'Traveler list'), target));
  await button(record(region(page, 'Traveler list'), target), 'Delete').click();
  await visible(dialog(page, 'Delete traveler'));
  await visible(record(region(page, 'Traveler list'), target));
  await button(dialog(page, 'Delete traveler'), 'Confirm deletion').click();
  await expect(record(region(page, 'Traveler list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Traveler list'), keep));
  await page.reload();
  await expect(record(region(page, 'Traveler list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Traveler list'), keep));
});

test('REQ-5.10: Delete only selected traveler records', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_batch', 'Travelers');
  const a = isolatedName('Traveler Batch A', testInfo);
  const b = isolatedName('Traveler Batch B', testInfo);
  const keep = isolatedName('Traveler Keep', testInfo);
  await createTraveler(page, a, IDS[0]);
  await createTraveler(page, b, IDS[1]);
  await createTraveler(page, keep, IDS[2]);
  await checkbox(region(page, 'Traveler list'), a).check();
  await checkbox(region(page, 'Traveler list'), b).check();
  await button(page, 'Delete selected').click();
  await button(dialog(page, 'Delete travelers'), 'Confirm deletion').click();
  await expect(record(region(page, 'Traveler list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Traveler list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Traveler list'), keep));
  await page.reload();
  await expect(record(region(page, 'Traveler list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Traveler list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Traveler list'), keep));
});
```

## REQ-5.11.spec.ts

Source : `tests/REQ-5.11.spec.ts`

```typescript
// requirement: REQ-5.11
import { test, expect } from "@playwright/test";
import { button, region, dialog, checkbox, record, records, visible, openHome, installClock, isolatedName, openCommon, createAddress } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.11: Delete one address after confirmation', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'address_delete', 'Addresses');
  const target = isolatedName('Address Delete A', testInfo);
  const keep = isolatedName('Address Keep A', testInfo);
  await createAddress(page, target);
  await createAddress(page, keep);
  await visible(record(region(page, 'Address list'), target));
  await button(record(region(page, 'Address list'), target), 'Delete').click();
  await visible(dialog(page, 'Delete address'));
  await visible(record(region(page, 'Address list'), target));
  await button(dialog(page, 'Delete address'), 'Confirm deletion').click();
  await expect(record(region(page, 'Address list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Address list'), keep));
  await page.reload();
  await expect(record(region(page, 'Address list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Address list'), keep));
});

test('REQ-5.11: Delete only selected address records', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'address_batch', 'Addresses');
  const a = isolatedName('Address Batch A', testInfo);
  const b = isolatedName('Address Batch B', testInfo);
  const keep = isolatedName('Address Keep', testInfo);
  await createAddress(page, a);
  await createAddress(page, b);
  await createAddress(page, keep);
  await checkbox(region(page, 'Address list'), a).check();
  await checkbox(region(page, 'Address list'), b).check();
  await button(page, 'Delete selected').click();
  await button(dialog(page, 'Delete addresses'), 'Confirm deletion').click();
  await expect(record(region(page, 'Address list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Address list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Address list'), keep));
  await page.reload();
  await expect(record(region(page, 'Address list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Address list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Address list'), keep));
});
```

## REQ-5.12.spec.ts

Source : `tests/REQ-5.12.spec.ts`

```typescript
// requirement: REQ-5.12
import { test, expect } from "@playwright/test";
import { button, region, dialog, checkbox, record, records, visible, openHome, installClock, isolatedName, openCommon, createContact } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.12: Delete one contact after confirmation', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'contact_delete', 'Contacts');
  const target = isolatedName('Contact Delete A', testInfo);
  const keep = isolatedName('Contact Keep A', testInfo);
  await createContact(page, target);
  await createContact(page, keep);
  await visible(record(region(page, 'Contact list'), target));
  await button(record(region(page, 'Contact list'), target), 'Delete').click();
  await visible(dialog(page, 'Delete contact'));
  await visible(record(region(page, 'Contact list'), target));
  await button(dialog(page, 'Delete contact'), 'Confirm deletion').click();
  await expect(record(region(page, 'Contact list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Contact list'), keep));
  await page.reload();
  await expect(record(region(page, 'Contact list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Contact list'), keep));
});

test('REQ-5.12: Delete only selected contact records', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'contact_batch_1', 'Contacts');
  const a = isolatedName('Contact Batch One A', testInfo);
  const b = isolatedName('Contact Batch One B', testInfo);
  const keep = isolatedName('Contact Keep One', testInfo);
  await createContact(page, a);
  await createContact(page, b);
  await createContact(page, keep);
  await checkbox(region(page, 'Contact list'), a).check();
  await checkbox(region(page, 'Contact list'), b).check();
  await button(page, 'Delete selected').click();
  await button(dialog(page, 'Delete contacts'), 'Confirm deletion').click();
  await expect(record(region(page, 'Contact list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Contact list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Contact list'), keep));
  await page.reload();
  await expect(record(region(page, 'Contact list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Contact list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Contact list'), keep));
});
```

## REQ-5.13.spec.ts

Source : `tests/REQ-5.13.spec.ts`

```typescript
// requirement: REQ-5.13
import { test, expect } from "@playwright/test";
import { button, region, dialog, checkbox, record, records, visible, openHome, installClock, isolatedName, openCommon, createInvoice } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.13: Delete one invoice title after confirmation', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_delete', 'Invoice titles');
  const target = isolatedName('Invoice Delete One', testInfo);
  const keep = isolatedName('Invoice Keep One', testInfo);
  await createInvoice(page, target, '91310000123456780B');
  await createInvoice(page, keep, '91310000123456781B');
  await visible(record(region(page, 'Invoice title list'), target));
  await button(record(region(page, 'Invoice title list'), target), 'Delete').click();
  await visible(dialog(page, 'Delete invoice title'));
  await visible(record(region(page, 'Invoice title list'), target));
  await button(dialog(page, 'Delete invoice title'), 'Confirm deletion').click();
  await expect(record(region(page, 'Invoice title list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Invoice title list'), keep));
  await page.reload();
  await expect(record(region(page, 'Invoice title list'), target)).toHaveCount(0);
  await visible(record(region(page, 'Invoice title list'), keep));
});

test('REQ-5.13: Delete only selected invoice title records', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_batch', 'Invoice titles');
  const a = isolatedName('Invoice Batch One', testInfo);
  const b = isolatedName('Invoice Batch Two', testInfo);
  const keep = isolatedName('Invoice Keep Two', testInfo);
  await createInvoice(page, a, '91310000123456780B');
  await createInvoice(page, b, '91310000123456781B');
  await createInvoice(page, keep, '91310000123456782B');
  await checkbox(region(page, 'Invoice title list'), a).check();
  await checkbox(region(page, 'Invoice title list'), b).check();
  await button(page, 'Delete selected').click();
  await button(dialog(page, 'Delete invoice titles'), 'Confirm deletion').click();
  await expect(record(region(page, 'Invoice title list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Invoice title list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Invoice title list'), keep));
  await page.reload();
  await expect(record(region(page, 'Invoice title list'), a)).toHaveCount(0);
  await expect(record(region(page, 'Invoice title list'), b)).toHaveCount(0);
  await visible(record(region(page, 'Invoice title list'), keep));
});
```

## REQ-5.14.spec.ts

Source : `tests/REQ-5.14.spec.ts`

```typescript
// requirement: REQ-5.14
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, textVisible, openHome, installClock, isolatedName, openCommon, createTraveler, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.14: Edit a saved traveler name', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_edit', 'Travelers');
  const original = isolatedName('Original Traveler', testInfo);
  const updated = isolatedName('Updated Traveler', testInfo);
  await createTraveler(page, original, IDS[0]);
  const before = await records(region(page, 'Traveler list')).count();
  await button(record(region(page, 'Traveler list'), original), 'Edit').click();
  await expect(field(region(page, 'Edit traveler'), 'ID number')).toHaveValue(IDS[0]);
  await field(region(page, 'Edit traveler'), 'Full name').fill(updated);
  await button(region(page, 'Edit traveler'), 'Save traveler').click();
  await expect(record(region(page, 'Traveler list'), original)).toHaveCount(0);
  await textVisible(record(region(page, 'Traveler list'), updated), '110101********1237');
  await expect(records(region(page, 'Traveler list'))).toHaveCount(before);
  await page.reload();
  await expect(record(region(page, 'Traveler list'), original)).toHaveCount(0);
  await textVisible(record(region(page, 'Traveler list'), updated), '110101********1237');
  await expect(records(region(page, 'Traveler list'))).toHaveCount(before);
});
```

## REQ-5.15.spec.ts

Source : `tests/REQ-5.15.spec.ts`

```typescript
// requirement: REQ-5.15
import { test, expect } from "@playwright/test";
import { button, region, record, heading, textVisible, openHome, installClock, isolatedName, openCommon, createAddress } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.15: Inspect a saved mailing address detail', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'address_detail', 'Addresses');
  const name = isolatedName('Address Detail Reader', testInfo);
  await createAddress(page, name);
  await button(record(region(page, 'Address list'), name), 'View address').click();
  await heading(page, 'Address details');
  for (const value of [name, 'Shanghai', 'Pudong New Area', 'No. 100 Century Avenue', '13800000027']) await textVisible(region(page, 'Address details'), value);
});
```

## REQ-5.16.spec.ts

Source : `tests/REQ-5.16.spec.ts`

```typescript
// requirement: REQ-5.16
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, textVisible, openHome, installClock, isolatedName, openCommon, createTraveler, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.16: Find a traveler created in the current session', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_search_created', 'Travelers');
  const name = isolatedName('Search New Traveler', testInfo);
  await createTraveler(page, name, IDS[0]);
  await field(page, 'Traveler name').fill(name);
  await button(page, 'Search travelers').click();
  await expect(records(region(page, 'Traveler list'))).toHaveCount(1);
  await textVisible(record(region(page, 'Traveler list'), name), '110101********1237');
});
```

## REQ-5.17.spec.ts

Source : `tests/REQ-5.17.spec.ts`

```typescript
// requirement: REQ-5.17
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, openHome, installClock, isolatedName, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.17: Exclude nonmatching notification contacts', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'contact_search', 'Contacts');
  await field(page, 'Contact name').fill(isolatedName('Absent Contact', testInfo));
  await button(page, 'Search contacts').click();
  await expect(records(region(page, 'Contact list'))).toHaveCount(0);
  await expect(record(region(page, 'Contact list'), 'Zhang San')).toHaveCount(0);
});
```

## REQ-5.18.spec.ts

Source : `tests/REQ-5.18.spec.ts`

```typescript
// requirement: REQ-5.18
import { test, expect } from "@playwright/test";
import { field, button, region, record, records, openHome, installClock, isolatedName, openCommon } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.18: Exclude nonmatching invoice titles', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'invoice_search', 'Invoice titles');
  await field(page, 'Search invoice titles').fill(isolatedName('Absent Invoice', testInfo));
  await button(page, 'Search').click();
  await expect(records(region(page, 'Invoice title list'))).toHaveCount(0);
  await expect(record(region(page, 'Invoice title list'), 'Shanghai Example Technology Co., Ltd.')).toHaveCount(0);
});
```

## REQ-5.19.spec.ts

Source : `tests/REQ-5.19.spec.ts`

```typescript
// requirement: REQ-5.19
import { test, expect } from "@playwright/test";
import { button, region, dialog, record, records, textVisible, openHome, installClock, isolatedName, openCommon, createTraveler, IDS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-5.19: Keep a traveler when deletion is declined', async ({ page }, testInfo) => {
  await openHome(page);
  await openCommon(page, 'traveler_decline', 'Travelers');
  const name = isolatedName('Keep Declined Traveler', testInfo);
  await createTraveler(page, name, IDS[0]);
  const before = await records(region(page, 'Traveler list')).count();
  await button(record(region(page, 'Traveler list'), name), 'Delete').click();
  await button(dialog(page, 'Delete traveler'), 'Keep traveler').click();
  await expect(dialog(page, 'Delete traveler')).toHaveCount(0);
  await textVisible(record(region(page, 'Traveler list'), name), '110101********1237');
  await expect(records(region(page, 'Traveler list'))).toHaveCount(before);
  await page.reload();
  await textVisible(record(region(page, 'Traveler list'), name), '110101********1237');
  await expect(records(region(page, 'Traveler list'))).toHaveCount(before);
});
```

## REQ-6.1.spec.ts

Source : `tests/REQ-6.1.spec.ts`

```typescript
// requirement: REQ-6.1
import { test, expect } from "@playwright/test";
import { action, textVisible, openHome, installClock, openPersonal } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.1: Read personal information with masking', async ({ page }, testInfo) => {
  await openHome(page);
  await openPersonal(page, 'profile_read');
  await action(page, 'My information').click();
  for (const value of ['138****0013', 'c***@example.com', 'Profile Reader', 'Li Ming', 'Male', '1990-01-01']) await textVisible(page, value);
});
```

## REQ-6.2.spec.ts

Source : `tests/REQ-6.2.spec.ts`

```typescript
// requirement: REQ-6.2
import { test, expect } from "@playwright/test";
import { field, button, action, textVisible, openHome, installClock, openPersonal } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.2: Persist edited profile fields', async ({ page }, testInfo) => {
  await openHome(page);
  await openPersonal(page, 'profile_edit');
  await action(page, 'My information').click();
  await button(page, 'Edit').click();
  await field(page, 'Nickname').fill('Profile Editor');
  await field(page, 'Real name').fill('Wang Lin');
  await field(page, 'Gender').selectOption({ label: 'Female' });
  await field(page, 'Date of birth').fill('1992-05-16');
  await button(page, 'Save').click();
  for (const value of ['Profile Editor', 'Wang Lin', 'Female', '1992-05-16']) await textVisible(page, value);
  await page.reload();
  for (const value of ['Profile Editor', 'Wang Lin', 'Female', '1992-05-16']) await textVisible(page, value);
});
```

## REQ-6.3.spec.ts

Source : `tests/REQ-6.3.spec.ts`

```typescript
// requirement: REQ-6.3
import { test, expect } from "@playwright/test";
import { button, region, visible, textVisible, openHome, installClock, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.3: Inspect security settings and reminder', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'profile_read');
  for (const name of ['Login password', 'Bound phone', 'Bound email']) {
   await visible(region(page, name));
   await visible(button(region(page, name), 'Change'));
  }
  await textVisible(page, 'Change your password regularly');
});
```

## REQ-6.4.spec.ts

Source : `tests/REQ-6.4.spec.ts`

```typescript
// requirement: REQ-6.4
import { test, expect } from "@playwright/test";
import { field, button, action, region, checkbox, visible, textVisible, alertText, openHome, installClock, openLogin, openSecurity, ACCOUNTS } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.4: Replace password and require reauthentication', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'password_change');
  await button(region(page, 'Login password'), 'Change').click();
  await field(page, 'Current password').fill('Travel1234');
  await field(page, 'New password').fill('NewTravel1234!');
  await field(page, 'Confirm new password').fill('NewTravel1234!');
  await textVisible(region(page, 'Password strength'), 'Strong');
  await button(page, 'Complete').click();
  await textVisible(page, 'Sign in again');
  await openHome(page);
  await openLogin(page);
  await field(page, 'Account').fill(ACCOUNTS.password_change.email!);
  await field(page, 'Password').fill('Travel1234');
  await checkbox(page, 'Agree to terms').check();
  await button(page, 'Log in').click();
  await alertText(page, 'Incorrect account or password');
  await field(page, 'Password').fill('NewTravel1234!');
  await button(page, 'Log in').click();
  await visible(action(page, 'My account'));
});
```

## REQ-6.5.spec.ts

Source : `tests/REQ-6.5.spec.ts`

```typescript
// requirement: REQ-6.5
import { test, expect } from "@playwright/test";
import { field, button, region, visible, heading, textVisible, openHome, installClock, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.5: Advance to new-phone verification', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'phone_binding');
  await button(region(page, 'Bound phone'), 'Change').click();
  await heading(page, 'Verify identity');
  await field(page, 'Login password').fill('Travel1234');
  await field(page, 'New phone').fill('13900000018');
  await button(page, 'Next, verify new phone').click();
  await heading(page, 'Verify new phone');
  await visible(field(page, 'Verification code'));
  await textVisible(page, 'Code sent to 13900000018');
});
```

## REQ-6.6.spec.ts

Source : `tests/REQ-6.6.spec.ts`

```typescript
// requirement: REQ-6.6
import { test, expect } from "@playwright/test";
import { field, button, region, visible, textVisible, openHome, installClock, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.6: Advance after current-email verification', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'email_binding');
  await button(region(page, 'Bound email'), 'Change').click();
  await textVisible(page, 'c***@example.com');
  await button(page, 'Send verification code').click();
  await field(page, 'Verification code').fill('123456');
  await button(page, 'Next, verify new email').click();
  await visible(field(page, 'New email'));
});
```

## REQ-6.7.spec.ts

Source : `tests/REQ-6.7.spec.ts`

```typescript
// requirement: REQ-6.7
import { test, expect } from "@playwright/test";
import { field, button, action, region, visible, openHome, installClock, loginOwner, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.7: Reject a password change with an incorrect current password', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'profile_read');
  await button(region(page, 'Login password'), 'Change').click();
  await field(page, 'Current password').fill('WrongPass123');
  await field(page, 'New password').fill('NewTravel1234!');
  await field(page, 'Confirm new password').fill('NewTravel1234!');
  await button(page, 'Complete').click();
  await visible(page.getByRole('alert'));
  await visible(field(page, 'Current password'));
  await expect(page.getByText('Sign in again', { exact: true })).not.toBeVisible();
  await openHome(page);
  await action(page, 'My account').hover();
  await page.getByRole('menuitem', { name: 'Log out', exact: true }).click();
  await loginOwner(page, 'profile_read');
  await visible(action(page, 'My account'));
});
```

## REQ-6.8.spec.ts

Source : `tests/REQ-6.8.spec.ts`

```typescript
// requirement: REQ-6.8
import { test, expect } from "@playwright/test";
import { field, button, region, visible, heading, openHome, installClock, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.8: Reject phone-change identity verification with wrong password', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'phone_binding');
  await button(region(page, 'Bound phone'), 'Change').click();
  await field(page, 'Login password').fill('WrongPass123');
  await field(page, 'New phone').fill('13900000018');
  await button(page, 'Next, verify new phone').click();
  await visible(page.getByRole('alert'));
  await heading(page, 'Verify identity');
  await expect(page.getByRole('heading', { name: 'Verify new phone', exact: true })).toHaveCount(0);
  await expect(page.getByText('Code sent to 13900000018', { exact: true })).not.toBeVisible();
});
```

## REQ-6.9.spec.ts

Source : `tests/REQ-6.9.spec.ts`

```typescript
// requirement: REQ-6.9
import { test, expect } from "@playwright/test";
import { field, button, region, visible, openHome, installClock, openSecurity } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-6.9: Reject an incorrect current-email verification code', async ({ page }, testInfo) => {
  await openHome(page);
  await openSecurity(page, 'email_binding');
  await button(region(page, 'Bound email'), 'Change').click();
  await button(page, 'Send verification code').click();
  await field(page, 'Verification code').fill('000000');
  await button(page, 'Next, verify new email').click();
  await visible(page.getByRole('alert'));
  await visible(field(page, 'Verification code'));
  await expect(field(page, 'New email')).not.toBeVisible();
});
```

## REQ-7.1.spec.ts

Source : `tests/REQ-7.1.spec.ts`

```typescript
// requirement: REQ-7.1
import { test, expect } from "@playwright/test";
import { radio, flight, visible, heading, openHome, installClock, openStatus } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.1: Open flight status service', async ({ page }, testInfo) => {
  await openHome(page);
  await openStatus(page);
  await heading(page, 'Flight status');
  await visible(radio(page, 'Flight number'));
  await visible(radio(page, 'Route'));
});
```

## REQ-7.2.spec.ts

Source : `tests/REQ-7.2.spec.ts`

```typescript
// requirement: REQ-7.2
import { test, expect } from "@playwright/test";
import { region, flight, textVisible, openHome, installClock, openStatus, queryStatusNumber } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.2: Show identified flight ground service details', async ({ page }, testInfo) => {
  await openHome(page);
  await openStatus(page);
  await queryStatusNumber(page, 'JD5162');
  for (const value of ['JD5162', 'Chengdu', 'Guangzhou', 'Scheduled', 'H14-H25', 'B12']) await textVisible(region(page, 'Flight details'), value);
  await textVisible(region(region(page, 'Flight details'), 'Baggage carousel'), '6');
});
```

## REQ-7.3.spec.ts

Source : `tests/REQ-7.3.spec.ts`

```typescript
// requirement: REQ-7.3
import { test, expect } from "@playwright/test";
import { field, button, region, radio, record, records, flight, textVisible, openHome, installClock, openStatus } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.3: Show matching route flight statuses', async ({ page }, testInfo) => {
  await openHome(page);
  await openStatus(page);
  await radio(page, 'Route').check();
  await field(page, 'Origin').fill('Shanghai');
  await field(page, 'Destination').fill('Beijing');
  await field(page, 'Departure date').fill('2026-07-21');
  await button(page, 'Search').click();
  await expect(records(region(page, 'Flight status results'))).toHaveCount(1);
  for (const value of ['Shanghai', 'Beijing', 'China Eastern', '09:00', '11:30', 'Scheduled']) await textVisible(record(region(page, 'Flight status results'), 'MU5234'), value);
});

test('REQ-7.3: Exchange status route without running query', async ({ page }, testInfo) => {
  await openHome(page);
  await openStatus(page);
  await radio(page, 'Route').check();
  await field(page, 'Origin').fill('Shanghai');
  await field(page, 'Destination').fill('Beijing');
  await button(page, 'Swap cities').click();
  await expect(field(page, 'Origin')).toHaveValue('Beijing');
  await expect(field(page, 'Destination')).toHaveValue('Shanghai');
  await expect(region(page, 'Flight status results')).not.toBeVisible();
});
```

## REQ-7.4.spec.ts

Source : `tests/REQ-7.4.spec.ts`

```typescript
// requirement: REQ-7.4
import { test, expect } from "@playwright/test";
import { action, region, flight, textVisible, openHome, installClock, loginOwner, openStatus, queryStatusNumber } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.4: Record and reuse a flight query', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'status_history_use');
  await openStatus(page);
  await queryStatusNumber(page, 'JD5162');
  await openStatus(page);
  await action(region(page, 'Search history'), 'JD5162').click();
  for (const value of ['JD5162', 'Chengdu', 'Guangzhou']) await textVisible(region(page, 'Flight details'), value);
});
```

## REQ-7.5.spec.ts

Source : `tests/REQ-7.5.spec.ts`

```typescript
// requirement: REQ-7.5
import { test, expect } from "@playwright/test";
import { button, action, region, visible, textVisible, openHome, installClock, loginOwner, openStatus, queryStatusNumber } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.5: Clear account search history', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'status_history_clear');
  await openStatus(page);
  await queryStatusNumber(page, 'MU5234');
  await openStatus(page);
  await visible(action(region(page, 'Search history'), 'MU5234'));
  await button(region(page, 'Search history'), 'Clear history').click();
  await expect(action(region(page, 'Search history'), 'MU5234')).toHaveCount(0);
  await textVisible(region(page, 'Search history'), 'No search history');
  await page.reload();
  await expect(action(region(page, 'Search history'), 'MU5234')).toHaveCount(0);
  await textVisible(region(page, 'Search history'), 'No search history');
});
```

## REQ-7.6.spec.ts

Source : `tests/REQ-7.6.spec.ts`

```typescript
// requirement: REQ-7.6
import { test, expect } from "@playwright/test";
import { field, region, radio, visible, openHome, installClock, openStatus } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.6: Switch flight-status query dimensions', async ({ page }, testInfo) => {
  await openHome(page);
  await openStatus(page);
  await radio(page, 'Route').check();
  await expect(radio(page, 'Route')).toBeChecked();
  await visible(field(page, 'Origin'));
  await visible(field(page, 'Destination'));
  await visible(field(page, 'Departure date'));
  await expect(page.getByRole('textbox', { name: 'Flight number', exact: true })).not.toBeVisible();
  await radio(page, 'Flight number').check();
  await expect(radio(page, 'Flight number')).toBeChecked();
  await visible(page.getByRole('textbox', { name: 'Flight number', exact: true }));
  await visible(field(page, 'Departure date'));
  await expect(field(page, 'Origin')).not.toBeVisible();
  await expect(field(page, 'Destination')).not.toBeVisible();
  await expect(region(page, 'Flight status results')).not.toBeVisible();
  await expect(region(page, 'Flight details')).not.toBeVisible();
});
```

## REQ-7.7.spec.ts

Source : `tests/REQ-7.7.spec.ts`

```typescript
// requirement: REQ-7.7
import { test, expect } from "@playwright/test";
import { field, button, action, region, radio, record, records, visible, textVisible, openHome, installClock, loginOwner, openStatus } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.7: Record and reuse a flight-status route query', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'status_route_history');
  await openStatus(page);
  await radio(page, 'Route').check();
  await field(page, 'Origin').fill('Shanghai');
  await field(page, 'Destination').fill('Beijing');
  await field(page, 'Departure date').fill('2026-07-21');
  await button(page, 'Search').click();
  await visible(record(region(page, 'Flight status results'), 'MU5234'));
  await openStatus(page);
  await action(region(page, 'Search history'), 'Shanghai - Beijing').click();
  await expect(records(region(page, 'Flight status results'))).toHaveCount(1);
  await textVisible(record(region(page, 'Flight status results'), 'MU5234'), 'Shanghai');
  await textVisible(record(region(page, 'Flight status results'), 'MU5234'), 'Beijing');
  await expect(field(page, 'Departure date')).toHaveValue('2026-07-21');
});
```

## REQ-7.8.spec.ts

Source : `tests/REQ-7.8.spec.ts`

```typescript
// requirement: REQ-7.8
import { test, expect } from "@playwright/test";
import { action, region, textVisible, openHome, installClock, loginOwner, openStatus, queryStatusNumber } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-7.8: Keep status search history private to its account', async ({ page }, testInfo) => {
  await openHome(page);
  await loginOwner(page, 'history_isolation');
  await openStatus(page);
  await queryStatusNumber(page, 'JD5162');
  await openHome(page);
  await action(page, 'My account').hover();
  await page.getByRole('menuitem', { name: 'Log out', exact: true }).click();
  await loginOwner(page, 'profile_read');
  await openStatus(page);
  await expect(action(region(page, 'Search history'), 'JD5162')).toHaveCount(0);
  await textVisible(region(page, 'Search history'), 'No search history');
});
```

## REQ-8.1.spec.ts

Source : `tests/REQ-8.1.spec.ts`

```typescript
// requirement: REQ-8.1
import { test, expect } from '@playwright/test';
import { openHome, openVouchers, installClock, tab, region } from './helpers';

test.beforeEach(async ({ page }) => { await installClock(page); });

test("REQ-8.1: Open reimbursement service entry", async ({ page }) => {
  await openHome(page);
  await openVouchers(page, 'voucher_read');
  for (const name of ['Pending', 'In progress', 'Completed']) await expect(tab(page, name)).toBeVisible();
  await expect(region(page, 'Issuance rules')).toBeVisible();
});
```

## REQ-8.2.spec.ts

Source : `tests/REQ-8.2.spec.ts`

```typescript
// requirement: REQ-8.2
import { test, expect } from "@playwright/test";
import { region, tab, record, records, visible, openHome, installClock, openVouchers } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-8.2: Read completed voucher and issuance rules', async ({ page }, testInfo) => {
  await openHome(page);
  await openVouchers(page, 'voucher_read');
  for (const name of ['Pending', 'In progress', 'Completed']) await visible(tab(page, name));
  await expect(region(page, 'Issuance rules')).toContainText('365');
  await tab(page, 'Completed').click();
  await expect(records(region(page, 'Completed vouchers'))).toHaveCount(1);
  await visible(record(region(page, 'Completed vouchers'), 'CTRIP20260718004'));
});
```

## REQ-8.3.spec.ts

Source : `tests/REQ-8.3.spec.ts`

```typescript
// requirement: REQ-8.3
import { test, expect } from "@playwright/test";
import { action, region, tab, record, records, visible, textVisible, openHome, installClock, openVouchers } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-8.3: Show currently eligible pending order', async ({ page }, testInfo) => {
  await openHome(page);
  await openVouchers(page, 'voucher_pending');
  await tab(page, 'Pending').click();
  await expect(records(region(page, 'Pending vouchers'))).toHaveCount(1);
  await visible(record(region(page, 'Pending vouchers'), 'CTRIP20260721005'));
});

test('REQ-8.3: Load older eligible order from past year', async ({ page }, testInfo) => {
  await openHome(page);
  await openVouchers(page, 'voucher_history');
  await tab(page, 'Pending').click();
  await action(page, 'View more orders from the past year').click();
  await expect(records(region(page, 'Pending vouchers'))).toHaveCount(1);
  await textVisible(record(region(page, 'Pending vouchers'), 'CTRIP20260514001'), '2026-05-14');
});

test('REQ-8.3: Show empty pending voucher state', async ({ page }, testInfo) => {
  await openHome(page);
  await openVouchers(page, 'voucher_read');
  await tab(page, 'Pending').click();
  await expect(records(region(page, 'Pending vouchers'))).toHaveCount(0);
  await textVisible(region(page, 'Pending vouchers'), 'No vouchers available');
});
```

## REQ-8.4.spec.ts

Source : `tests/REQ-8.4.spec.ts`

```typescript
// requirement: REQ-8.4
import { test, expect } from "@playwright/test";
import { region, tab, record, records, textVisible, openHome, installClock, openVouchers } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-8.4: Keep eligible reimbursement orders scoped to account', async ({ page }, testInfo) => {
  await openHome(page);
  await openVouchers(page, 'profile_read');
  await tab(page, 'Pending').click();
  await expect(records(region(page, 'Pending vouchers'))).toHaveCount(0);
  await textVisible(region(page, 'Pending vouchers'), 'No vouchers available');
  await expect(record(region(page, 'Pending vouchers'), 'CTRIP20260721005')).toHaveCount(0);
  await expect(record(region(page, 'Pending vouchers'), 'CTRIP20260514001')).toHaveCount(0);
});
```

## REQ-9.1.spec.ts

Source : `tests/REQ-9.1.spec.ts`

```typescript
// requirement: REQ-9.1
import { test, expect } from "@playwright/test";
import { heading, openHome, installClock, openAirport } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-9.1: Open airport guide', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirport(page);
  await heading(page, 'Airport guide');
});
```

## REQ-9.2.spec.ts

Source : `tests/REQ-9.2.spec.ts`

```typescript
// requirement: REQ-9.2
import { test, expect } from "@playwright/test";
import { button, region, visible, textVisible, openHome, installClock, openAirport } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-9.2: Read popular airport links', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirport(page);
  for (const name of ['Beijing Capital Airport', 'Shanghai Pudong Airport', 'Guangzhou Baiyun Airport']) await visible(region(page, 'Popular airports').getByRole('link', { name, exact: true }));
});

test('REQ-9.2: Browse domestic cities by initial', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirport(page);
  await button(region(page, 'Domestic airports'), 'C').click();
  for (const name of ['Chengdu', 'Chongqing', 'Changchun']) await visible(region(page, 'Domestic airports').getByRole('link', { name, exact: true }));
});

test('REQ-9.2: Read city weather snapshot', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirport(page);
  await textVisible(region(page, 'Today weather'), 'Beijing');
  await textVisible(region(page, 'Today weather'), '-5°C to 3°C');
  await visible(region(page, 'Today weather').getByRole('link', { name: 'Boarding process', exact: true }));
});
```

## REQ-9.3.spec.ts

Source : `tests/REQ-9.3.spec.ts`

```typescript
// requirement: REQ-9.3
import { test, expect } from "@playwright/test";
import { region, tab, record, textVisible, openHome, installClock, openAirportDetails } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-9.3: Read default airport overview', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirportDetails(page);
  await expect(tab(page, 'Overview')).toHaveAttribute('aria-selected', 'true');
  await tab(page, 'Overview').click();
  for (const value of ['Beijing', '3 runways', "China's first national gateway"]) await textVisible(region(page, 'Airport overview'), value);
});

test('REQ-9.3: Read airport bus timetable', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirportDetails(page);
  await tab(page, 'Transportation').click();
  for (const value of ['Fangzhuang', '06:00', '21:00', '30 minutes']) await textVisible(record(region(page, 'City buses'), 'Fangzhuang line'), value);
});

test('REQ-9.3: Read airport medical hotline', async ({ page }, testInfo) => {
  await openHome(page);
  await openAirportDetails(page);
  await tab(page, 'Phone numbers').click();
  await textVisible(record(page, 'Medical first aid center'), '010-64541100');
});
```

## REQ-9.4.spec.ts

Source : `tests/REQ-9.4.spec.ts`

```typescript
// requirement: REQ-9.4
import { test, expect } from "@playwright/test";
import { action, region, tab, visible, heading, openHome, installClock } from "./helpers";

test.beforeEach(async ({ page }) => { await installClock(page); });

test('REQ-9.4: Open domestic airport directory', async ({ page }, testInfo) => {
  await openHome(page);
  await action(page, 'Flights').click();
  await action(page, 'More services').click();
  await action(page, 'Domestic airport directory').click();
  await heading(page, 'Airport guide');
  await expect(tab(page, 'Domestic airports')).toHaveAttribute('aria-selected', 'true');
  await visible(region(page, 'Domestic airports').getByRole('link', { name: 'Chengdu', exact: true }));
});

test('REQ-9.4: Open international airport directory', async ({ page }, testInfo) => {
  await openHome(page);
  await action(page, 'Flights').click();
  await action(page, 'More services').click();
  await action(page, 'International airport directory').click();
  await heading(page, 'Airport guide');
  await expect(tab(page, 'International and Hong Kong, Macau, Taiwan airports')).toHaveAttribute('aria-selected', 'true');
  await visible(region(page, 'International and Hong Kong, Macau, Taiwan airports').getByRole('link', { name: 'Hong Kong International Airport', exact: true }));
});
```
