# prestashop — spécifications REQ

Fichiers sources regroupés : 55.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
// requirement: REQ-1.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.1: Discover homepage", async ({ page }) => {
  await home(page);
  for (const name of ['Logo', 'CLOTHES', 'Sign in', 'Cart']) await expect(action(nav(page), name)).toBeVisible();
  await expect(nav(page).getByRole('searchbox', { name: 'Search', exact: true })).toBeVisible();
  await expect(nav(page).getByRole('combobox', { name: 'Language', exact: true })).toBeVisible();
  await expect(action(nav(page), 'Cart')).toContainText('0');
  for (const name of ['Carousel', 'Popular Products', 'Promotions', 'Newsletter']) await expect(region(page, name)).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Popular Products', exact: true })).toBeVisible();
  await expect(action(region(page, 'Popular Products'), DETAIL)).toBeVisible();
  await expect(page.getByRole('contentinfo')).toBeVisible();
});

test("REQ-1.1: Use responsive keyboard navigation", async ({ page }) => {
  await home(page);
  const controls = [action(nav(page), 'Logo'), action(nav(page), 'CLOTHES'), nav(page).getByRole('searchbox', { name: 'Search', exact: true }), nav(page).getByRole('combobox', { name: 'Language', exact: true }), action(nav(page), 'Sign in'), action(nav(page), 'Cart')];
  for (const control of controls) await tabTo(page, control);
  await page.setViewportSize({ width: 390, height: 844 });
  const menu = action(nav(page), 'Menu');
  await tabTo(page, menu);
  await page.keyboard.press('Enter');
  await expect(action(nav(page), 'CLOTHES')).toBeVisible();
  await tabTo(page, action(nav(page), 'CLOTHES'));
});
```

## REQ-1.2.spec.ts

Source : `tests/REQ-1.2.spec.ts`

```typescript
// requirement: REQ-1.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.2: Browse Men and return with logo", async ({ page }) => {
  await home(page);
  await action(nav(page), 'CLOTHES').hover();
  for (const name of ['Men', 'Women']) await expect(action(nav(page), name)).toBeVisible();
  await action(nav(page), 'Men').click();
  await expect(page.getByRole('heading', { name: 'Men', exact: true })).toBeVisible();
  await expect(card(page, DETAIL)).toBeVisible();
  await expect(page.getByRole('combobox', { name: 'Sort by', exact: true })).toBeVisible();
  await action(nav(page), 'Logo').click();
  await expect(page.getByRole('heading', { name: 'Popular Products', exact: true })).toBeVisible();
  await expect(action(region(page, 'Popular Products'), DETAIL)).toBeVisible();
});

test("REQ-1.2: Open subcategory by keyboard", async ({ page }) => {
  await home(page);
  await tabTo(page, action(nav(page), 'CLOTHES'));
  await page.keyboard.press('Enter');
  await expect(action(nav(page), 'Women')).toBeVisible();
  await tabTo(page, action(nav(page), 'Men'));
  await page.keyboard.press('Enter');
  await expect(page.getByRole('heading', { name: 'Men', exact: true })).toBeVisible();
});
```

## REQ-1.3.spec.ts

Source : `tests/REQ-1.3.spec.ts`

```typescript
// requirement: REQ-1.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.3: Suggest and search shirt", async ({ page }) => {
  await home(page);
  const search = nav(page).getByRole('searchbox', { name: 'Search', exact: true });
  await search.focus(); await expect(search).toBeFocused();
  await search.fill('shirt');
  await expect(region(page, 'Search suggestions').getByText(DETAIL, { exact: true })).toBeVisible();
  await search.press('Enter');
  await expect(card(page, DETAIL)).toBeVisible();
});
```

## REQ-1.4.spec.ts

Source : `tests/REQ-1.4.spec.ts`

```typescript
// requirement: REQ-1.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.4: Advance automatically", async ({ page }) => {
  await home(page);
  const before = await slideIdentity(page);
  await expect.poll(() => slideIdentity(page), { timeout: 5_000, intervals: [50, 100] }).not.toEqual(before);
});

test("REQ-1.4: Advance with Next", async ({ page }) => {
  await home(page);
  const before = await slideIdentity(page);
  await action(region(page, 'Carousel'), 'Next').click();
  await expect.poll(() => slideIdentity(page), { timeout: 2_000 }).not.toEqual(before);
});

test("REQ-1.4: Shop from promotion", async ({ page }) => {
  await home(page);
  await action(region(page, 'Carousel'), 'Shop now').click();
  await expect(page.getByRole('heading', { name: DETAIL, exact: true }).or(page.getByRole('heading', { name: 'Men', exact: true }))).toBeVisible();
  await expect(page.getByRole('heading', { name: DETAIL, exact: true }).or(card(page, DETAIL))).toBeVisible();
});
```

## REQ-1.5.spec.ts

Source : `tests/REQ-1.5.spec.ts`

```typescript
// requirement: REQ-1.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.5: Open popular t-shirt", async ({ page }) => {
  await home(page);
  await action(region(page, 'Popular Products'), DETAIL).click();
  await expect(page.getByRole('heading', { name: DETAIL, exact: true })).toBeVisible();
  await expect(action(page, 'Add to cart')).toBeVisible();
});
```

## REQ-1.6.spec.ts

Source : `tests/REQ-1.6.spec.ts`

```typescript
// requirement: REQ-1.6
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.6: Inspect empty cart", async ({ page }) => {
  await home(page); await action(nav(page), 'Cart').click();
  await expect(page.getByRole('heading', { name: 'Shopping cart', exact: true })).toBeVisible();
  await expect(page.getByText(/(?:cart is empty|no items in your cart)/i)).toBeVisible();
  await expect(cartRow(page, CART)).toHaveCount(0);
});
```

## REQ-1.7.spec.ts

Source : `tests/REQ-1.7.spec.ts`

```typescript
// requirement: REQ-1.7
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-1.7: Preview popular product without leaving home", async ({ page }) => {
  await home(page);
  const popular = region(page, 'Popular Products');
  const product = region(popular, `Product ${DETAIL}`); await product.hover();
  await action(product, 'Quick view').click();
  const preview = page.getByRole('dialog', { name: `Quick view ${DETAIL}`, exact: true });
  await expect(preview).toBeVisible(); await expect(preview).toContainText(DETAIL);
  await expectMoney(region(preview, 'Sale price'), 24);
  await action(preview, 'Close').click(); await expect(preview).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Popular Products', exact: true })).toBeVisible();
  await expect(action(nav(page), 'Cart')).toContainText('0');
});
```

## REQ-2.1.spec.ts

Source : `tests/REQ-2.1.spec.ts`

```typescript
// requirement: REQ-2.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.1: Inspect category and breadcrumb", async ({ page }) => {
  await home(page); await men(page);
  await expect(page.getByRole('heading', { name: 'Men', exact: true })).toBeVisible();
  await expect(region(page, 'Category description')).toContainText('Men');
  const breadcrumb = page.getByRole('navigation', { name: 'Breadcrumb', exact: true });
  await expect(breadcrumb).toHaveText(/Home\s*.*CLOTHES\s*.*Men/);
  await expect(count(page)).toBeVisible();
  await expect(page.getByRole('combobox', { name: 'Sort by', exact: true })).toBeVisible();
  await expect(region(page, 'Product list')).toBeVisible();
});

test("REQ-2.1: Return to parent category", async ({ page }) => {
  await home(page); await men(page);
  await action(page.getByRole('navigation', { name: 'Breadcrumb', exact: true }), 'CLOTHES').click();
  await expect(page.getByRole('heading', { name: 'CLOTHES', exact: true })).toBeVisible();
  await expect(action(region(page, 'Subcategories'), 'Men')).toBeVisible();
});

test("REQ-2.1: Browse Women from parent", async ({ page }) => {
  await home(page); await action(nav(page), 'CLOTHES').click();
  await expect(action(region(page, 'Subcategories'), 'Men')).toBeVisible();
  await action(region(page, 'Subcategories'), 'Women').click();
  await expect(page.getByRole('heading', { name: 'Women', exact: true })).toBeVisible();
  await expect(page.getByRole('combobox', { name: 'Sort by', exact: true })).toBeVisible();
});
```

## REQ-2.2.spec.ts

Source : `tests/REQ-2.2.spec.ts`

```typescript
// requirement: REQ-2.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.2: Inspect card and hover actions", async ({ page }) => {
  await home(page); await men(page);
  const product = card(page, DETAIL);
  await expect(product.getByRole('img', { name: DETAIL, exact: true })).toBeVisible();
  await expect(action(product, DETAIL)).toBeVisible();
  await expect(product.getByText('Sale', { exact: true })).toBeVisible();
  await expectMoney(region(product, 'Sale price'), 24); await expectMoney(region(product, 'Regular price'), 30);
  await product.hover();
  for (const name of ['Quick view', 'Wishlist', 'White']) await expect(action(product, name)).toBeVisible();
});

test("REQ-2.2: Open card using keyboard", async ({ page }) => {
  await home(page); await men(page);
  await tabTo(page, action(card(page, DETAIL), DETAIL)); await page.keyboard.press('Enter');
  await expect(page.getByRole('heading', { name: DETAIL, exact: true })).toBeVisible();
  await expect(action(page, 'Add to cart')).toBeVisible();
});
```

## REQ-2.3.spec.ts

Source : `tests/REQ-2.3.spec.ts`

```typescript
// requirement: REQ-2.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.3: Filter in-stock products", async ({ page }) => {
  await home(page); await men(page);
  await page.getByRole('checkbox', { name: 'In stock', exact: true }).check();
  await expect(card(page, WHITE)).toBeVisible(); await expect(card(page, BLACK)).toHaveCount(0);
});

test("REQ-2.3: Filter White color", async ({ page }) => {
  await home(page); await men(page);
  await page.getByRole('checkbox', { name: 'White', exact: true }).check();
  await expect(card(page, WHITE)).toBeVisible(); await expect(card(page, BLACK)).toHaveCount(0);
});

test("REQ-2.3: Filter minimum price", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  await page.getByLabel('Minimum price', { exact: true }).fill('20');
  await page.getByLabel('Minimum price', { exact: true }).blur();
  await expect(count(page)).not.toHaveText(before);
  await expect(card(page, WHITE)).toBeVisible(); await expect(card(page, BLACK)).toHaveCount(0);
  await expect.poll(async () => (await listingPrices(page)).every(p => p >= 20)).toBe(true);
});

test("REQ-2.3: Clear applied filters", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const stock = page.getByRole('checkbox', { name: 'In stock', exact: true }); await stock.check();
  await expect(card(page, BLACK)).toHaveCount(0); await expect(card(page, WHITE)).toBeVisible();
  await action(page, 'Clear all').click();
  await expect(stock).not.toBeChecked();
  await expect(card(page, BLACK)).toBeVisible(); await expect(card(page, WHITE)).toBeVisible();
  await expect(count(page)).toHaveText(before);
});
```

## REQ-2.4.spec.ts

Source : `tests/REQ-2.4.spec.ts`

```typescript
// requirement: REQ-2.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.4: Sort current prices ascending", async ({ page }) => {
  await home(page); await men(page);
  const sort = page.getByRole('combobox', { name: 'Sort by', exact: true });
  await sort.selectOption({ label: 'Price, low to high' });
  await expect(sort.getByRole('option', { name: 'Price, low to high', exact: true })).toHaveJSProperty('selected', true);
  await expect(card(page, WHITE)).toBeVisible();
  await expect.poll(async () => { const p = await listingPrices(page); return p.length >= 2 && p.every((v, i) => i === 0 || p[i - 1] <= v); }).toBe(true);
});
```

## REQ-2.5.spec.ts

Source : `tests/REQ-2.5.spec.ts`

```typescript
// requirement: REQ-2.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.5: Inspect first page and browse second", async ({ page }) => {
  await home(page); await men(page);
  await expect(count(page)).toHaveText('Showing 1-12 of 13 item(s)');
  const cards = region(page, 'Product list').getByRole('region', { name: /^Product / });
  await expect(cards).toHaveCount(12); const before = await cards.allTextContents();
  await action(page.getByRole('navigation', { name: 'Pagination', exact: true }), 'Next').click();
  await expect(count(page)).toHaveText('Showing 13-13 of 13 item(s)');
  await expect(cards).toHaveCount(1); const after = await cards.allTextContents();
  expect(after).not.toEqual(before); expect(before).not.toContain(after[0]);
});
```

## REQ-2.6.spec.ts

Source : `tests/REQ-2.6.spec.ts`

```typescript
// requirement: REQ-2.6
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.6: Filter products on sale", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const filter = region(page, 'Filters').getByRole('checkbox', { name: 'On sale', exact: true });
  await filter.check(); await expect(filter).toBeChecked();
  await expect(card(page, 'Hummingbird detail t-shirt')).toBeVisible();
  await expect(card(page, 'White t-shirt')).toHaveCount(0);
  await expect(count(page)).not.toHaveText(before);
});
```

## REQ-2.7.spec.ts

Source : `tests/REQ-2.7.spec.ts`

```typescript
// requirement: REQ-2.7
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.7: Filter product size", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const filter = region(page, 'Filters').getByRole('checkbox', { name: 'M', exact: true });
  await filter.check(); await expect(filter).toBeChecked();
  await expect(card(page, 'White t-shirt')).toBeVisible();
  await expect(card(page, 'Black mug')).toHaveCount(0);
  await expect(count(page)).not.toHaveText(before);
});
```

## REQ-2.8.spec.ts

Source : `tests/REQ-2.8.spec.ts`

```typescript
// requirement: REQ-2.8
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.8: Filter product composition", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const filter = region(page, 'Filters').getByRole('checkbox', { name: 'Cotton', exact: true });
  await filter.check(); await expect(filter).toBeChecked();
  await expect(card(page, 'White t-shirt')).toBeVisible();
  await expect(card(page, 'Black mug')).toHaveCount(0);
  await expect(count(page)).not.toHaveText(before);
});
```

## REQ-2.9.spec.ts

Source : `tests/REQ-2.9.spec.ts`

```typescript
// requirement: REQ-2.9
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.9: Filter product brand", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const filter = region(page, 'Filters').getByRole('checkbox', { name: 'Hummingbird', exact: true });
  await filter.check(); await expect(filter).toBeChecked();
  await expect(card(page, 'Hummingbird detail t-shirt')).toBeVisible();
  await expect(card(page, 'White t-shirt')).toHaveCount(0);
  await expect(count(page)).not.toHaveText(before);
});
```

## REQ-2.10.spec.ts

Source : `tests/REQ-2.10.spec.ts`

```typescript
// requirement: REQ-2.10
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-2.10: Combine filters and clear them", async ({ page }) => {
  await home(page); await men(page);
  const before = await count(page).innerText();
  const products = region(page, 'Product list').getByRole('region', { name: /^Product / });
  const identities = await products.allTextContents();
  const stock = page.getByRole('checkbox', { name: 'In stock', exact: true }); await stock.check();
  const minimum = page.getByLabel('Minimum price', { exact: true }); await minimum.fill('25'); await minimum.blur();
  await expect(stock).toBeChecked(); await expect(minimum).toHaveValue('25');
  await expect(card(page, CART)).toBeVisible(); await expect(card(page, WHITE)).toHaveCount(0); await expect(card(page, BLACK)).toHaveCount(0);
  await expect.poll(async () => (await listingPrices(page)).every(p => p >= 25)).toBe(true);
  await action(page, 'Clear all').click(); await expect(stock).not.toBeChecked(); await expect(minimum).toHaveValue(/^(?:0)?$/);
  await expect(count(page)).toHaveText(before); await expect(products).toHaveText(identities);
});
```

## REQ-3.1.spec.ts

Source : `tests/REQ-3.1.spec.ts`

```typescript
// requirement: REQ-3.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.1: Inspect selected product", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  await expect(page.getByRole('heading', { name: DETAIL, exact: true })).toBeVisible();
  await expect(action(page, 'Add to cart')).toBeVisible();
  const images = region(page, 'Product images');
  await expect(images.getByRole('img', { name: DETAIL, exact: true })).toHaveCount(1);
  await expect(images.getByRole('img', { name: DETAIL, exact: true })).toBeVisible();
  await expect(action(images, 'Zoom')).toBeVisible();
  const info = region(page, 'Product information'); await expect(info).toContainText(DETAIL);
  await expectMoney(region(info, 'Sale price'), 24); await expectMoney(region(info, 'Regular price'), 30);
  await expect(info).toContainText('20%'); await expect(info).toContainText(/tax/i); await expect(info).toContainText(/regular.fit/i);
});
```

## REQ-3.2.spec.ts

Source : `tests/REQ-3.2.spec.ts`

```typescript
// requirement: REQ-3.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.2: Choose M and White", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  const size = page.getByRole('combobox', { name: 'Size', exact: true });
  await size.selectOption({ label: 'M' });
  await expect(size.getByRole('option', { name: 'M', exact: true })).toHaveJSProperty('selected', true);
  await page.getByRole('radio', { name: 'White', exact: true }).check();
  await expect(page.getByRole('radio', { name: 'White', exact: true })).toBeChecked();
});

test("REQ-3.2: Adjust and directly enter quantity", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  const q = page.getByLabel('Quantity', { exact: true }); await expect(q).toHaveValue('1');
  await action(page, 'Increase quantity').click(); await expect(q).toHaveValue('2');
  await action(page, 'Decrease quantity').click(); await expect(q).toHaveValue('1');
  const decrease = action(page, 'Decrease quantity');
  if (await decrease.isEnabled()) await decrease.click();
  await expect(q).toHaveValue('1');
  await q.fill('3'); await expect(q).toHaveValue('3');
});

test("REQ-3.2: Reject quantity exceeding stock", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  await page.getByLabel('Quantity', { exact: true }).fill('999'); await action(page, 'Add to cart').click();
  await expect(page.getByRole('alert')).toContainText(/(?:insufficient|not enough|exceeds).*stock|stock.*(?:insufficient|not enough)/i);
  await action(nav(page), 'Cart').click(); await expect(cartRow(page, DETAIL)).toHaveCount(0);
});
```

## REQ-3.3.spec.ts

Source : `tests/REQ-3.3.spec.ts`

```typescript
// requirement: REQ-3.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.3: Add default product", async ({ page }) => {
  await home(page); await openProduct(page, CART); await expect(page.getByLabel('Quantity', { exact: true })).toHaveValue('1');
  await action(page, 'Add to cart').click(); await expect(success(page)).toBeVisible(); await expect(success(page)).toContainText(CART);
  await expect(action(nav(page), 'Cart')).toContainText('1');
});

test("REQ-3.3: Continue on same product", async ({ page }) => {
  await home(page); await addProduct(page, CART);
  await action(success(page), 'Continue shopping').click(); await expect(success(page)).toHaveCount(0);
  await expect(page.getByRole('heading', { name: CART, exact: true })).toBeVisible(); await expect(action(page, 'Add to cart')).toBeVisible();
});

test("REQ-3.3: Proceed from confirmation to cart", async ({ page }) => {
  await home(page); await addProduct(page, CART); await action(success(page), 'Proceed to checkout').click();
  await expect(page.getByRole('heading', { name: 'Shopping cart', exact: true })).toBeVisible();
  await expect(cartRow(page, CART)).toBeVisible(); await expectMoney(region(cartRow(page, CART), 'Subtotal'), 25);
});
```

## REQ-3.4.spec.ts

Source : `tests/REQ-3.4.spec.ts`

```typescript
// requirement: REQ-3.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.4: Read description tab", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); await page.getByRole('tab', { name: 'Description', exact: true }).click();
  await expect(page.getByRole('tabpanel', { name: 'Description', exact: true })).toContainText(/regular.fit/i);
});

test("REQ-3.4: Read details tab", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); await page.getByRole('tab', { name: 'Product Details', exact: true }).click();
  const panel = page.getByRole('tabpanel', { name: 'Product Details', exact: true });
  for (const text of ['Reference', 'HB-DETAIL', 'Data sheet', 'cotton', 'Features']) await expect(panel).toContainText(text);
  await expect(panel).toContainText(/regular.fit/i);
});
```

## REQ-3.5.spec.ts

Source : `tests/REQ-3.5.spec.ts`

```typescript
// requirement: REQ-3.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.5: Read existing review", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); const reviews = region(page, 'Reviews'); await reviews.scrollIntoViewIfNeeded();
  await expect(reviews).toContainText('Good fit'); await expect(reviews).toContainText(/Average rating\s*:?\s*4(?:\.0)?/i);
});

test("REQ-3.5: Require sign-in before review", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); const reviews = region(page, 'Reviews');
  await reviews.scrollIntoViewIfNeeded(); const before = await reviews.innerText(); await action(reviews, 'Write your review').click();
  const prompt = page.getByRole('dialog', { name: 'Sign in required', exact: true }); await expect(prompt).toBeVisible(); await expect(prompt).toContainText(DETAIL);
  await expect(reviews).toHaveText(before, { useInnerText: true });
});

test("REQ-3.5: Require sign-in before wishlist", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); await action(page, 'Wishlist').click();
  const prompt = page.getByRole('dialog', { name: 'Sign in required', exact: true }); await expect(prompt).toBeVisible(); await expect(prompt).toContainText(DETAIL);
  await expect(action(nav(page), 'Sign in')).toBeVisible(); await expect(action(nav(page), 'Sign out')).toHaveCount(0);
});
```

## REQ-3.6.spec.ts

Source : `tests/REQ-3.6.spec.ts`

```typescript
// requirement: REQ-3.6
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.6: Inspect recommendations and viewing history", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  const recent = region(page, 'Recently viewed'); await recent.scrollIntoViewIfNeeded(); await expect(recent.getByText(DETAIL, { exact: true })).toBeVisible();
  const related = region(page, 'Related products'); await related.scrollIntoViewIfNeeded();
  const names = ['Hummingbird cart t-shirt', 'Hummingbird checkout-step t-shirt', 'Hummingbird order-confirmation t-shirt', 'Hummingbird order-complete t-shirt', 'Hummingbird order-history t-shirt', 'Hummingbird wishlist t-shirt', WHITE, BLACK, ...[1,2,3,4].map(i => `Catalog item ${i}`)];
  await expect.poll(async () => { for (const name of names) if (await action(related, name).isVisible()) return true; return false; }).toBe(true);
});
```

## REQ-3.7.spec.ts

Source : `tests/REQ-3.7.spec.ts`

```typescript
// requirement: REQ-3.7
import { test, expect } from '@playwright/test';
import { home, action, region, openProduct, DETAIL } from './helpers';

test('REQ-3.7: Switch product thumbnail image', async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  const images = region(page, 'Product images');
  const main = images.getByRole('img', { name: DETAIL, exact: true });
  await expect(main).toHaveCount(1); await expect(main).toBeVisible();
  // Compare only public resource identities; do not download or inspect image contents.
  await expect(main).toHaveAttribute('src', /\S+/);
  const front = await main.getAttribute('src');
  await action(images, 'Back').click();
  await expect(main).toHaveCount(1); await expect(main).toBeVisible();
  await expect.poll(() => main.getAttribute('src')).not.toBe(front);
  await action(images, 'Front').click();
  await expect(main).toHaveAttribute('src', front!);
  await expect(page.getByRole('heading', { name: DETAIL, exact: true })).toBeVisible();
});
```

## REQ-3.8.spec.ts

Source : `tests/REQ-3.8.spec.ts`

```typescript
// requirement: REQ-3.8
import { test, expect } from '@playwright/test';
import { home, action, region, openProduct, DETAIL } from './helpers';

test('REQ-3.8: Open and close enlarged product image', async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  const images = region(page, 'Product images');
  const main = images.getByRole('img', { name: DETAIL, exact: true });
  await expect(main).toHaveAttribute('src', /\S+/);
  const front = await main.getAttribute('src');
  await action(images, 'Back').click();
  await expect.poll(() => main.getAttribute('src')).not.toBe(front);
  const selected = await main.getAttribute('src');
  await action(images, 'Zoom').click();
  const zoom = page.getByRole('dialog', { name: 'Product image', exact: true });
  await expect(zoom).toBeVisible();
  const enlarged = zoom.getByRole('img', { name: DETAIL, exact: true });
  await expect(enlarged).toHaveCount(1); await expect(enlarged).toBeVisible();
  await action(zoom, 'Close').click(); await expect(zoom).toHaveCount(0);
  await expect(main).toHaveCount(1); await expect(main).toBeVisible();
  await expect(main).toHaveAttribute('src', selected!);
  await expect(page.getByRole('heading', { name: DETAIL, exact: true })).toBeVisible();
});
```

## REQ-3.9.spec.ts

Source : `tests/REQ-3.9.spec.ts`

```typescript
// requirement: REQ-3.9
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-3.9: Update price and stock for selected variant", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL); const size = page.getByRole('combobox', { name: 'Size', exact: true });
  const info = region(page, 'Product information'); await expectMoney(region(info, 'Sale price'), 24);
  await size.selectOption({ label: 'L' }); await page.getByRole('radio', { name: 'Black', exact: true }).check();
  await expect(size.getByRole('option', { name: 'L', exact: true })).toHaveJSProperty('selected', true); await expect(page.getByRole('radio', { name: 'Black', exact: true })).toBeChecked();
  await expectMoney(region(info, 'Sale price'), 36); await expectMoney(region(info, 'Regular price'), 45);
  await expect(info.getByRole('status', { name: 'Stock', exact: true })).toHaveText('Available stock: 2');
  await size.selectOption({ label: 'M' }); await page.getByRole('radio', { name: 'White', exact: true }).check();
  await expectMoney(region(info, 'Sale price'), 24); await expectMoney(region(info, 'Regular price'), 30);
  await expect(info.getByRole('status', { name: 'Stock', exact: true })).toHaveText('Available stock: 50');
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
// requirement: REQ-4.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-4.1: Inspect cart row and totals", async ({ page }) => {
  await home(page); await cartSetup(page, CART); const row = cartRow(page, CART);
  await expect(row.getByRole('img', { name: CART, exact: true })).toBeVisible(); await expect(row).toContainText(CART);
  await expect(row).toContainText(/Size\s*:?\s*M/); await expect(row).toContainText(/Color\s*:?\s*White/);
  await expectMoney(region(row, 'Unit price'), 25); await expect(row.getByLabel('Quantity', { exact: true })).toHaveValue('1');
  await expectMoney(region(row, 'Subtotal'), 25); await expect(action(row, 'Delete')).toBeVisible();
  const summary = region(page, 'Cart summary'); await expectMoney(region(summary, 'Items subtotal'), 25);
  await expectMoney(region(summary, 'Shipping'), 5); await expectMoney(region(summary, 'Total'), 30);
  await expect(summary).toContainText(/tax/i); await expect(region(summary, 'Discount')).toHaveCount(0);
});
```

## REQ-4.2.spec.ts

Source : `tests/REQ-4.2.spec.ts`

```typescript
// requirement: REQ-4.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-4.2: Increase cart quantity", async ({ page }) => {
  await home(page); await cartSetup(page, CART); const row = cartRow(page, CART); await action(row, 'Increase quantity').click();
  await expect(row.getByLabel('Quantity', { exact: true })).toHaveValue('2'); await expectMoney(region(row, 'Subtotal'), 50);
  await expectMoney(region(region(page, 'Cart summary'), 'Total'), 55);
});

test("REQ-4.2: Delete cart product", async ({ page }) => {
  await home(page); await cartSetup(page, CART); await action(cartRow(page, CART), 'Delete').click();
  await expect(cartRow(page, CART)).toHaveCount(0); await expect(page.getByText(/(?:cart is empty|no items in your cart)/i)).toBeVisible();
  await expectMoney(region(region(page, 'Cart summary'), 'Items subtotal'), 0); await expectMoney(region(region(page, 'Cart summary'), 'Total'), 0);
});
```

## REQ-4.3.spec.ts

Source : `tests/REQ-4.3.spec.ts`

```typescript
// requirement: REQ-4.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-4.3: Return to browsing", async ({ page }) => {
  await home(page); await cartSetup(page, CART); await action(page, 'Continue shopping').click();
  await expect(page.getByRole('heading', { name: 'Men', exact: true })).toBeVisible(); await expect(card(page, CART)).toBeVisible();
  await expect(action(nav(page), 'Cart')).toContainText('1');
});

test("REQ-4.3: Enter checkout with selected cart", async ({ page }) => {
  await home(page); await cartSetup(page, CART); await action(page, 'Proceed to checkout').click();
  await expect(region(page, 'Personal Information')).toBeVisible(); await expect(region(page, 'Order summary')).toContainText(CART);
});
```

## REQ-4.4.spec.ts

Source : `tests/REQ-4.4.spec.ts`

```typescript
// requirement: REQ-4.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-4.4: Edit cart quantity directly", async ({ page }) => {
  await home(page); await cartSetup(page, CART); const row = cartRow(page, CART); const quantity = row.getByLabel('Quantity', { exact: true });
  await quantity.fill('3'); await quantity.blur(); await expect(quantity).toHaveValue('3'); await expectMoney(region(row, 'Unit price'), 25);
  await expectMoney(region(row, 'Subtotal'), 75); const summary = region(page, 'Cart summary');
  await expectMoney(region(summary, 'Items subtotal'), 75); await expectMoney(region(summary, 'Total'), 80); await expect(action(nav(page), 'Cart')).toContainText('3');
});
```

## REQ-4.5.spec.ts

Source : `tests/REQ-4.5.spec.ts`

```typescript
// requirement: REQ-4.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-4.5: Carry selected variant into cart", async ({ page }) => {
  await home(page); await openProduct(page, DETAIL);
  await page.getByRole('combobox', { name: 'Size', exact: true }).selectOption({ label: 'L' }); await page.getByRole('radio', { name: 'Black', exact: true }).check();
  await page.getByLabel('Quantity', { exact: true }).fill('2'); await action(page, 'Add to cart').click(); await expect(success(page)).toContainText(DETAIL); await action(success(page), 'Proceed to checkout').click();
  const row = cartRow(page, DETAIL); await expect(row).toContainText(/Size\s*:?\s*L/); await expect(row).toContainText(/Color\s*:?\s*Black/); await expect(row.getByLabel('Quantity', { exact: true })).toHaveValue('2');
  await expectMoney(region(row, 'Unit price'), 36); await expectMoney(region(row, 'Subtotal'), 72);
  const summary = region(page, 'Cart summary'); await expectMoney(region(summary, 'Items subtotal'), 72); await expectMoney(region(summary, 'Shipping'), 5); await expectMoney(region(summary, 'Discount'), 18); await expectMoney(region(summary, 'Total'), 77);
});
```

## REQ-5.1.spec.ts

Source : `tests/REQ-5.1.spec.ts`

```typescript
// requirement: REQ-5.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.1: Start anonymous checkout", async ({ page }) => {
  await home(page); await cartSetup(page, STEP); await action(page, 'Proceed to checkout').click();
  await expect(region(page, 'Personal Information')).toBeVisible(); await expect(region(page, 'Order summary')).toContainText(STEP);
});

test("REQ-5.1: Inspect signed-in customer", async ({ page }) => {
  await home(page); await login(page, 'checkout_user'); await createAddress(page, 'Home'); await cartSetup(page, STEP); await action(page, 'Proceed to checkout').click();
  await expect(region(page, 'Personal Information')).toContainText('prestashop_checkout_user@example.com'); await addressesStep(page);
  await expect(region(page, 'Addresses')).toBeVisible();
});
```

## REQ-5.2.spec.ts

Source : `tests/REQ-5.2.spec.ts`

```typescript
// requirement: REQ-5.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.2: Select Home address", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_address_user', STEP); const addresses = region(page, 'Addresses');
  const radio = addresses.getByRole('radio', { name: 'Home', exact: true }); await radio.check(); await expect(radio).toBeChecked();
  await expect(addresses).toContainText('1 Commerce Road'); await action(addresses, 'Continue').click();
  await expect(region(page, 'Shipping Method')).toBeVisible(); await expect(region(page, 'Order summary')).toContainText(STEP);
});
```

## REQ-5.3.spec.ts

Source : `tests/REQ-5.3.spec.ts`

```typescript
// requirement: REQ-5.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.3: Save new checkout address", async ({ page }) => {
  await home(page); await login(page, 'checkout_new_address_user'); await cartSetup(page, STEP); await action(page, 'Proceed to checkout').click(); await addressesStep(page);
  await action(region(page, 'Addresses'), 'Add new address').click(); await fillAddress(page, 'Office'); await action(page, 'Save').click();
  await expect(region(page, 'Addresses')).toContainText('Office'); await expect(region(page, 'Addresses')).toContainText('1 Commerce Road');
});
```

## REQ-5.4.spec.ts

Source : `tests/REQ-5.4.spec.ts`

```typescript
// requirement: REQ-5.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.4: Use separate invoice address", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_invoice_user', STEP);
  await region(page, 'Addresses').getByRole('checkbox', { name: 'Use same address', exact: true }).uncheck();
  await expect(region(page, 'Invoice address')).toBeVisible(); await expect(region(page, 'Invoice address')).toContainText('Home');
});

test("REQ-5.4: Choose Delivery", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_invoice_user', STEP); await shippingStep(page);
  const shipping = region(page, 'Shipping Method'); await expect(shipping.getByRole('radio', { name: 'Delivery', exact: true })).toBeVisible();
  await expectMoney(region(shipping, 'Shipping cost'), 5); await shipping.getByRole('radio', { name: 'Delivery', exact: true }).check();
  await expect(shipping.getByRole('radio', { name: 'Delivery', exact: true })).toBeChecked();
  await expect(region(page, 'Order summary')).toContainText(STEP); await expectMoney(region(region(page, 'Order summary'), 'Total'), 31);
});
```

## REQ-5.5.spec.ts

Source : `tests/REQ-5.5.spec.ts`

```typescript
// requirement: REQ-5.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.5: Choose bank wire and read terms", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_invoice_user', STEP); await paymentStep(page);
  const payment = region(page, 'Payment'); const bank = payment.getByRole('radio', { name: 'Bank wire', exact: true }); await expect(bank).toBeVisible(); await bank.check(); await expect(bank).toBeChecked();
  const terms = payment.getByRole('checkbox', { name: 'Terms and conditions', exact: true }); await terms.check(); await expect(terms).toBeChecked();
  await payment.getByRole('link', { name: 'Terms and conditions', exact: true }).click();
  await expect(region(page, 'Terms and conditions')).toBeVisible(); await expect(region(page, 'Terms and conditions')).not.toHaveText(/^\s*$/);
});

test("REQ-5.5: Require terms before completion", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_invoice_user', STEP); await paymentStep(page); const payment = region(page, 'Payment');
  await payment.getByRole('radio', { name: 'Bank wire', exact: true }).check(); const terms = payment.getByRole('checkbox', { name: 'Terms and conditions', exact: true }); await terms.uncheck();
  const place = action(payment, 'Place order'); if (await place.isEnabled()) await place.click();
  await expect(page.getByRole('heading', { name: 'Order confirmation', exact: true })).toHaveCount(0); await expect(payment).toBeVisible(); await expect(terms).not.toBeChecked();
});
```

## REQ-5.6.spec.ts

Source : `tests/REQ-5.6.spec.ts`

```typescript
// requirement: REQ-5.6
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.6: Place order for selected product", async ({ page }) => {
  await home(page); const product = 'Hummingbird order-confirmation t-shirt'; await checkoutSetup(page, 'checkout_6_6_user', product); await paymentStep(page); await placeOrder(page);
  await expect(page.getByRole('heading', { name: 'Order confirmation', exact: true })).toBeVisible(); await expect(region(page, 'Order details')).toContainText(product);
});

test("REQ-5.6: Inspect completed order and continue shopping", async ({ page }) => {
  await home(page); const product = 'Hummingbird order-complete t-shirt'; await checkoutSetup(page, 'checkout_6_7_user', product); await paymentStep(page); await placeOrder(page);
  await expect(page.getByRole('heading', { name: 'Order confirmation', exact: true })).toBeVisible(); await expect(region(page, 'Order reference')).toContainText(/\S+/);
  const details = region(page, 'Order details'); for (const text of [product, 'Delivery', 'Bank wire', '1 Commerce Road']) await expect(details).toContainText(text);
  await expect(details).toContainText(/Quantity\s*:?\s*1/); await expectMoney(region(details, 'Total'), 33);
  await action(page, 'Continue shopping').click(); await expect(page.getByRole('heading', { name: 'Popular Products', exact: true })).toBeVisible();
  await expect(nav(page).getByRole('searchbox', { name: 'Search', exact: true })).toBeVisible(); for (const name of ['My account', 'Cart']) await expect(action(nav(page), name)).toBeVisible();
});
```

## REQ-5.7.spec.ts

Source : `tests/REQ-5.7.spec.ts`

```typescript
// requirement: REQ-5.7
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.7: Edit shipping address during checkout", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_address_user', STEP); await action(region(page, 'Addresses'), 'Edit address Home').click();
  await expect(page.getByLabel('Alias', { exact: true })).toHaveValue('Home'); await page.getByLabel('Address', { exact: true }).fill('88 Market Street'); await action(page, 'Save').click();
  const addresses = region(page, 'Addresses'); await expect(addresses).toContainText('88 Market Street'); await expect(region(page, 'Order summary')).toContainText(STEP);
  await addresses.getByRole('radio', { name: 'Home', exact: true }).check(); await action(addresses, 'Continue').click(); await expect(region(page, 'Shipping Method')).toBeVisible();
});
```

## REQ-5.8.spec.ts

Source : `tests/REQ-5.8.spec.ts`

```typescript
// requirement: REQ-5.8
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.8: Reopen completed shipping step", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_invoice_user', STEP); await paymentStep(page);
  await action(page, 'Edit Shipping Method').click(); const shipping = region(page, 'Shipping Method'); await expect(shipping.getByRole('radio', { name: 'Delivery', exact: true })).toBeChecked();
  await action(shipping, 'Continue').click(); await expect(region(page, 'Payment').getByRole('radio', { name: 'Bank wire', exact: true })).toBeVisible();
  await expect(region(page, 'Order summary')).toContainText(STEP); await expectMoney(region(region(page, 'Order summary'), 'Total'), 31);
  await expect(page.getByRole('heading', { name: 'Order confirmation', exact: true })).toHaveCount(0);
});
```

## REQ-5.9.spec.ts

Source : `tests/REQ-5.9.spec.ts`

```typescript
// requirement: REQ-5.9
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-5.9: Collapse completed address step and reopen it", async ({ page }) => {
  await home(page); await checkoutSetup(page, 'checkout_address_user', STEP);
  const addresses = region(page, 'Addresses'); const choice = addresses.getByRole('radio', { name: 'Home', exact: true }); await choice.check(); await action(addresses, 'Continue').click();
  await expect(choice).not.toBeVisible(); await expect(action(page, 'Edit Addresses')).toBeVisible(); await expect(region(page, 'Shipping Method').getByRole('radio', { name: 'Delivery', exact: true })).toBeVisible();
  await action(page, 'Edit Addresses').click(); await expect(choice).toBeVisible(); await expect(choice).toBeChecked(); await expect(region(page, 'Order summary')).toContainText(STEP);
});
```

## REQ-6.1.spec.ts

Source : `tests/REQ-6.1.spec.ts`

```typescript
// requirement: REQ-6.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-6.1: Open sign-in entry", async ({ page }) => {
  await home(page); await action(nav(page), 'Sign in').click();
  for (const name of ['Email', 'Password']) await expect(page.getByLabel(name, { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: /^sign in$/i })).toBeVisible(); await expect(action(page, 'No account? Create one here')).toBeVisible();
});

test("REQ-6.1: Reveal password and sign in", async ({ page }) => {
  await home(page); await action(nav(page), 'Sign in').click();
  await page.getByLabel('Email', { exact: true }).fill('prestashop_user@example.com'); await expect(page.getByLabel('Email', { exact: true })).toHaveValue('prestashop_user@example.com');
  const password = page.getByLabel('Password', { exact: true }); await password.fill('ShopPass123!'); await expect(password).toHaveAttribute('type', 'password');
  await action(page, 'SHOW').click(); await expect(password).toHaveAttribute('type', 'text'); await expect(password).toHaveValue('ShopPass123!');
  const remember = page.getByRole('checkbox', { name: 'Remember me', exact: true }); await remember.check(); await expect(remember).toBeChecked();
  await page.getByRole('button', { name: /^sign in$/i }).click(); await expect(nav(page)).toContainText('Store');
  for (const name of ['My account', 'Sign out']) await expect(action(nav(page), name)).toBeVisible();
});
```

## REQ-6.2.spec.ts

Source : `tests/REQ-6.2.spec.ts`

```typescript
// requirement: REQ-6.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-6.2: Create new customer", async ({ page }) => {
  await home(page); await action(nav(page), 'Sign in').click(); await action(page, 'No account? Create one here').click();
  const mr = page.getByRole('radio', { name: 'Mr.', exact: true }); await mr.check(); await expect(mr).toBeChecked();
  const values = { 'First name': 'New', 'Last name': 'Customer', Email: 'new_customer_7_3@example.com', Password: 'ShopPass123!', Birthdate: '1995-08-21' };
  for (const [name, value] of Object.entries(values)) { await page.getByLabel(name, { exact: true }).fill(value); await expect(page.getByLabel(name, { exact: true })).toHaveValue(value); }
  for (const name of ['Receive offers', 'Newsletter', 'Terms']) { const c = page.getByRole('checkbox', { name, exact: true }); await c.check(); await expect(c).toBeChecked(); }
  await action(page, 'Save').click(); await expect(page.getByText('New Customer', { exact: true })).toBeVisible(); await expect(action(nav(page), 'My account')).toBeVisible();
});
```

## REQ-6.3.spec.ts

Source : `tests/REQ-6.3.spec.ts`

```typescript
// requirement: REQ-6.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-6.3: Request existing-account reset", async ({ page }) => {
  await home(page); await action(nav(page), 'Sign in').click(); await action(page, 'Forgot your password?').click();
  await page.getByLabel('Email', { exact: true }).fill('prestashop_user@example.com'); await expect(page.getByLabel('Email', { exact: true })).toHaveValue('prestashop_user@example.com');
  await action(page, 'Send').click(); const message = page.getByRole('status', { name: 'Password reset confirmation', exact: true });
  await expect(message).toContainText('prestashop_user@example.com'); await expect(message).toContainText(/(?:sent|send).*email|email.*(?:sent|send)/i);
});
```

## REQ-6.4.spec.ts

Source : `tests/REQ-6.4.spec.ts`

```typescript
// requirement: REQ-6.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-6.4: Sign out from account", async ({ page }) => {
  await home(page); await login(page, 'user'); await account(page); await action(nav(page), 'Sign out').click();
  await expect(action(nav(page), 'Sign in')).toBeVisible(); await expect(action(nav(page), 'Cart')).toBeVisible(); await expect(action(nav(page), 'Sign out')).toHaveCount(0);
  await expect(action(region(page, 'Popular Products'), DETAIL)).toBeVisible();
});
```

## REQ-7.1.spec.ts

Source : `tests/REQ-7.1.spec.ts`

```typescript
// requirement: REQ-7.1
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.1: Inspect account overview", async ({ page }) => {
  await home(page); await login(page, 'user'); await account(page); await expect(page.getByRole('heading', { name: 'My account', exact: true })).toBeVisible();
  await expect(region(page, 'Account overview')).toContainText('Store User'); for (const name of ['Information', 'Addresses', 'Order history and details', 'Wishlist']) await expect(action(region(page, 'Account overview'), name)).toBeVisible();
});
```

## REQ-7.2.spec.ts

Source : `tests/REQ-7.2.spec.ts`

```typescript
// requirement: REQ-7.2
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.2: Save email then password", async ({ page }) => {
  await home(page); await login(page, 'profile_user'); await account(page); await action(region(page, 'Account overview'), 'Information').click();
  await page.getByLabel('Current password', { exact: true }).fill('ShopPass123!'); await page.getByLabel('Email', { exact: true }).fill('prestashop_profile_user_next@example.com'); await action(page, 'Save').click();
  await expect(page.getByRole('status', { name: 'Profile update', exact: true })).toContainText(/saved|updated/i); await expect(page.getByLabel('Email', { exact: true })).toHaveValue('prestashop_profile_user_next@example.com');
  await page.getByLabel('Current password', { exact: true }).fill('ShopPass123!'); await page.getByLabel('New password', { exact: true }).fill('ShopPass456!'); await action(page, 'Save').click();
  await expect(page.getByRole('status', { name: 'Profile update', exact: true })).toContainText(/saved|updated/i);
  await action(nav(page), 'Sign out').click(); await loginEmail(page, 'prestashop_profile_user_next@example.com', 'ShopPass456!'); await expect(action(nav(page), 'My account')).toBeVisible();
});
```

## REQ-7.3.spec.ts

Source : `tests/REQ-7.3.spec.ts`

```typescript
// requirement: REQ-7.3
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.3: View Home address", async ({ page }) => {
  await home(page); await login(page, 'address_view_user'); await createAddress(page, 'Home'); await account(page); await action(region(page, 'Account overview'), 'Addresses').click();
  await expect(page.getByRole('article', { name: 'Home', exact: true })).toBeVisible(); await expect(page.getByRole('article', { name: 'Home', exact: true })).toContainText('1 Commerce Road');
});

test("REQ-7.3: Create Office address", async ({ page }) => {
  await home(page); await login(page, 'address_create_user'); await account(page); await action(region(page, 'Account overview'), 'Addresses').click();
  await expect(page.getByRole('article')).toHaveCount(0); await action(page, 'Create new address').click(); await fillAddress(page, 'Office'); await action(page, 'Save').click();
  const office = page.getByRole('article', { name: 'Office', exact: true }); await expect(office).toHaveCount(1); await expect(office).toBeVisible();
  for (const text of ['Store', 'User', '1 Commerce Road', '200000', 'Shanghai', 'China', '13800000020']) await expect(office).toContainText(text);
});
```

## REQ-7.4.spec.ts

Source : `tests/REQ-7.4.spec.ts`

```typescript
// requirement: REQ-7.4
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.4: Update Home street", async ({ page }) => {
  await home(page); await login(page, 'address_edit_user'); await createAddress(page, 'Home'); const homeAddress = page.getByRole('article', { name: 'Home', exact: true }); await action(homeAddress, 'Update').click();
  await expect(page.getByLabel('Alias', { exact: true })).toHaveValue('Home'); await expect(page.getByLabel('Address', { exact: true })).toHaveValue('1 Commerce Road');
  await page.getByLabel('Address', { exact: true }).fill('88 Market Street'); await action(page, 'Save').click(); await expect(homeAddress).toContainText('88 Market Street');
});

test("REQ-7.4: Delete Home address", async ({ page }) => {
  await home(page); await login(page, 'address_delete_user'); await createAddress(page, 'Home'); const address = page.getByRole('article', { name: 'Home', exact: true }); await expect(address).toBeVisible();
  await confirmDeletion(page, action(address, 'Delete')); await expect(address).toHaveCount(0); await expect(action(page, 'Create new address')).toBeVisible();
});
```

## REQ-7.5.spec.ts

Source : `tests/REQ-7.5.spec.ts`

```typescript
// requirement: REQ-7.5
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.5: Inspect historical order list", async ({ page }) => {
  await home(page); await history(page); const row = historyRow(page); await expect(row).toHaveCount(1);
  for (const text of ['PS-HISTORY-001', HISTORY_PRODUCT, '2026-07-18', 'Delivered']) await expect(row).toContainText(text); await expectMoney(region(row, 'Total'), 34);
  await expect(region(page, 'Order history').getByRole('row').filter({ has: page.getByRole('button', { name: /^details$/i }).or(page.getByRole('link', { name: /^details$/i })) })).toHaveCount(1);
});

test("REQ-7.5: Inspect selected order details", async ({ page }) => {
  await home(page); await history(page); await action(historyRow(page), 'Details').click(); const details = region(page, 'Order details');
  for (const text of [HISTORY_PRODUCT, '1 Commerce Road', 'Shanghai', '200000', 'China', 'Bank wire']) await expect(details).toContainText(text);
});
```

## REQ-7.6.spec.ts

Source : `tests/REQ-7.6.spec.ts`

```typescript
// requirement: REQ-7.6
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.6: Reorder historical product", async ({ page }) => {
  await home(page); await history(page); await action(historyRow(page), 'Reorder').click();
  await expect(page.getByRole('heading', { name: 'Shopping cart', exact: true })).toBeVisible(); await expect(cartRow(page, HISTORY_PRODUCT)).toBeVisible(); await expectMoney(region(cartRow(page, HISTORY_PRODUCT), 'Subtotal'), 29);
});

test("REQ-7.6: Download historical invoice", async ({ page }) => {
  await home(page); await history(page); const pending = page.waitForEvent('download'); await action(historyRow(page), 'PDF').click(); const download = await pending;
  expect(await download.failure()).toBeNull(); expect(download.suggestedFilename()).toMatch(/PS-HISTORY-001.*\.pdf$/i);
  const stream = await download.createReadStream(); if (!stream) throw new Error('Missing invoice download stream');
  const chunks: Buffer[] = []; for await (const chunk of stream) chunks.push(Buffer.from(chunk)); expect(Buffer.concat(chunks).subarray(0, 5).toString()).toBe('%PDF-');
});
```

## REQ-7.7.spec.ts

Source : `tests/REQ-7.7.spec.ts`

```typescript
// requirement: REQ-7.7
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.7: Inspect seeded wishlist and products", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_view_user'); const favorite = wishlist(page, 'Favorites'); await expect(favorite).toBeVisible(); await action(favorite, 'Favorites').click();
  const product = wishlistProduct(page); await expect(product).toBeVisible(); await expect(product).toContainText(WISH_PRODUCT); await expect(action(product, 'Add to cart')).toBeVisible();
});

test("REQ-7.7: Create Holiday Picks wishlist", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_create_user'); await action(page, 'Create new wishlist').click(); const dialog = page.getByRole('dialog', { name: 'Create new wishlist', exact: true }); await expect(dialog).toBeVisible();
  await dialog.getByLabel('Name', { exact: true }).fill('Holiday Picks'); await action(dialog, 'Save').click(); await expect(wishlist(page, 'Holiday Picks')).toHaveCount(1); await expect(wishlist(page, 'Holiday Picks')).toBeVisible();
});
```

## REQ-7.8.spec.ts

Source : `tests/REQ-7.8.spec.ts`

```typescript
// requirement: REQ-7.8
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.8: Rename Favorites wishlist", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_rename_user'); await createWishlist(page, 'Favorites'); await action(wishlist(page, 'Favorites'), 'Edit').click();
  await expect(page.getByLabel('Name', { exact: true })).toHaveValue('Favorites'); await page.getByLabel('Name', { exact: true }).fill('Holiday Picks'); await action(page, 'Save').click();
  await expect(wishlist(page, 'Holiday Picks')).toHaveCount(1); await expect(wishlist(page, 'Favorites')).toHaveCount(0);
});

test("REQ-7.8: Delete Favorites wishlist", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_delete_user'); await createWishlist(page, 'Favorites'); await expect(wishlist(page, 'Favorites')).toBeVisible();
  await confirmDeletion(page, action(wishlist(page, 'Favorites'), 'Delete')); await expect(wishlist(page, 'Favorites')).toHaveCount(0); await expect(action(page, 'Create new wishlist')).toBeVisible();
});
```

## REQ-7.9.spec.ts

Source : `tests/REQ-7.9.spec.ts`

```typescript
// requirement: REQ-7.9
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.9: Remove Favorites product", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_remove_user'); await action(wishlist(page, 'Favorites'), 'Favorites').click(); await expect(wishlistProduct(page)).toBeVisible();
  await confirmDeletion(page, action(wishlistProduct(page), 'Remove')); await expect(wishlistProduct(page)).toHaveCount(0);
});

test("REQ-7.9: Add Favorites product to cart", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_cart_user'); await action(wishlist(page, 'Favorites'), 'Favorites').click(); await action(wishlistProduct(page), 'Add to cart').click();
  await expect(action(nav(page), 'Cart')).toContainText(/\b1\b/);
  if (await success(page).isVisible()) await action(success(page), 'Continue shopping').click();
  await action(nav(page), 'Cart').click(); await expect(cartRow(page, WISH_PRODUCT)).toBeVisible();
});
```

## REQ-7.10.spec.ts

Source : `tests/REQ-7.10.spec.ts`

```typescript
// requirement: REQ-7.10
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.10: Delete only the selected address", async ({ page }) => {
  await home(page); await login(page, 'address_delete_user'); await createAddress(page, 'Home'); await createAddress(page, 'Office');
  await confirmDeletion(page, action(page.getByRole('article', { name: 'Home', exact: true }), 'Delete')); await expect(page.getByRole('article', { name: 'Home', exact: true })).toHaveCount(0);
  const office = page.getByRole('article', { name: 'Office', exact: true }); await expect(office).toHaveCount(1); await expect(office).toBeVisible(); await expect(office).toContainText('1 Commerce Road'); await expect(office).toContainText('13800000020');
});
```

## REQ-7.11.spec.ts

Source : `tests/REQ-7.11.spec.ts`

```typescript
// requirement: REQ-7.11
import { test, expect } from '@playwright/test';
import { home, nav, action, region, card, count, tabTo, men, openProduct, slideIdentity, expectMoney, listingPrices, cartRow, success, addProduct, cartSetup, login, loginEmail, account, createAddress, fillAddress, addressesStep, checkoutSetup, shippingStep, paymentStep, placeOrder, confirmDeletion, history, historyRow, wishlistPage, createWishlist, wishlist, wishlistProduct, DETAIL, CART, STEP, WHITE, BLACK, HISTORY_PRODUCT, WISH_PRODUCT } from './helpers';

test("REQ-7.11: Delete only the selected wishlist", async ({ page }) => {
  await home(page); await wishlistPage(page, 'wishlist_delete_user'); await createWishlist(page, 'Favorites'); await createWishlist(page, 'Holiday Picks');
  await confirmDeletion(page, action(wishlist(page, 'Favorites'), 'Delete')); await expect(wishlist(page, 'Favorites')).toHaveCount(0);
  const remaining = wishlist(page, 'Holiday Picks'); await expect(remaining).toHaveCount(1); await expect(remaining).toBeVisible(); await expect(action(remaining, 'Holiday Picks')).toBeVisible();
  await action(remaining, 'Holiday Picks').click();
  await expect(page.getByRole('heading', { name: 'Holiday Picks', exact: true })).toBeVisible();
});
```
