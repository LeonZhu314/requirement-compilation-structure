# stackoverflow — spécifications REQ

Fichiers sources regroupés : 52.

## REQ-1.1.spec.ts

Source : `tests/REQ-1.1.spec.ts`

```typescript
import { test, expect, entry, action, region, mainNav } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-1.1

test('REQ-1.1: Show the anonymous homepage', async ({ page, browser }, info) => {
  await entry(page);
  await expect(page.getByRole('banner')).toContainText('Stack Overflow');
  await expect(page.getByRole('banner').getByRole('searchbox', { name: 'Search', exact: true })).toBeVisible();
  for (const name of ['Products','Log in','Sign up']) await expect(action(page.getByRole('banner'), name)).toBeVisible();
  for (const name of ['Home','Questions','Tags','Users']) await expect(action(mainNav(page), name)).toBeVisible();
  const feed = region(page, 'Question feed');
  for (const name of ['Ask Question','Newest','Active']) await expect(action(feed, name)).toBeVisible();
  const summary = region(feed, `Question ${retryTitle}`);
  await expect(action(summary, retryTitle)).toBeVisible();
  for (const tag of ['node.js','http','retry']) await expect(action(summary, tag)).toBeVisible();
  for (const metric of ['votes','answers','views']) await expect(summary).toContainText(new RegExp(metric, 'i'));
  for (const name of ['The Overflow Blog','Hot Network Questions']) {
    const widget = region(page, name);
    await expect(widget).toBeVisible();
    expect(await widget.getByRole('link').count()).toBeGreaterThan(0);
  }
});
```

## REQ-1.2.spec.ts

Source : `tests/REQ-1.2.spec.ts`

```typescript
import { test, expect, entry, action, region, mainNav } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-1.2

test('REQ-1.2: Open major community sections', async ({ page, browser }, info) => {
  await entry(page);
  for (const [name, content] of [['Questions','Question feed'],['Tags','Tags'],['Users','Users'],['Home','Question feed']]) {
    await action(mainNav(page), name).click();
    await expect(action(mainNav(page), name)).toHaveAttribute('aria-current', 'page');
    await expect(region(page, content)).toBeVisible();
  }
  await expect(action(region(page,'Question feed'),'Next page')).toBeVisible();
  await action(mainNav(page), 'Users').click();
  await expect(region(page, 'Users')).toContainText('Helpful User');
  await expect(region(page, 'Users')).toContainText('Stack User');
});
```

## REQ-1.3.spec.ts

Source : `tests/REQ-1.3.spec.ts`

```typescript
import { test, expect, entry, openQuestion, action, region, post } from './helpers';
import { body, retryTitle } from './fixtures/data';

// requirement: REQ-1.3

test('REQ-1.3: Read without an account', async ({ page, browser }, info) => {
  await entry(page); await openQuestion(page,retryTitle);
  await expect(page.getByRole('heading',{name:retryTitle,exact:true})).toBeVisible();
  await expect(post(page)).toContainText(body);
  for (const tag of ['node.js','http','retry']) await expect(action(post(page),tag)).toBeVisible();
  for (const name of ['Log in','Sign up']) await expect(action(page.getByRole('banner'),name)).toBeVisible();
  await expect(region(page,'Log in')).toHaveCount(0);
});
```

## REQ-2.1.spec.ts

Source : `tests/REQ-2.1.spec.ts`

```typescript
import { test, expect, login, openLogin, action, field } from './helpers';
import { password } from './fixtures/data';

// requirement: REQ-2.1

test('REQ-2.1: Sign in and retain session', async ({ page, browser }, info) => {
  await login(page, 'stack_user');
  await page.reload();
  await expect(action(page.getByRole('banner'), 'Stack User')).toBeVisible();
  await expect(action(page.getByRole('banner'), 'Log in')).toHaveCount(0);
});

test('REQ-2.1: Reject empty credentials', async ({ page, browser }, info) => {
  const form = await openLogin(page);
  await action(form, 'Log in').click();
  await expect(form.getByText('Email cannot be empty', { exact: true })).toBeVisible();
  await expect(form.getByText('Password cannot be empty', { exact: true })).toBeVisible();
  await expect(form).toBeVisible();
});

test('REQ-2.1: Reject malformed email', async ({ page, browser }, info) => {
  const form = await openLogin(page);
  await field(form, 'Email').fill('invalid-email-format');
  await field(form, 'Password').fill('Password123!');
  await action(form, 'Log in').click();
  await expect(form.getByText('The email is not a valid email address', { exact: true })).toBeVisible();
  await expect(form).toBeVisible();
  await expect(action(page.getByRole('banner'), 'Stack User')).toHaveCount(0);
});

test('REQ-2.1: Reject unknown account', async ({ page, browser }, info) => {
  const form = await openLogin(page);
  await field(form, 'Email').fill('unknown_user@example.com');
  await field(form, 'Password').fill('Password123!');
  await action(form, 'Log in').click();
  await expect(form.getByText('No account found with this email', { exact: true })).toBeVisible();
  await expect(form).toBeVisible();
  await expect(action(page.getByRole('banner'), 'Stack User')).toHaveCount(0);
});

test('REQ-2.1: Reject wrong password', async ({ page, browser }, info) => {
  const form = await openLogin(page);
  await field(form, 'Email').fill('stack_user@example.com');
  await field(form, 'Password').fill('WrongPassword123!');
  await action(form, 'Log in').click();
  await expect(form.getByText('The email or password does not match any account', { exact: true })).toBeVisible();
  await expect(form).toBeVisible();
  await expect(action(page.getByRole('banner'), 'Stack User')).toHaveCount(0);
});

test('REQ-2.1: Toggle password visibility', async ({ page, browser }, info) => {
  const form = await openLogin(page);
  await expect(action(form, 'Forgot password?')).toBeVisible();
  await expect(action(form, 'Sign up')).toBeVisible();
  await field(form, 'Password').fill(password);
  await action(form, 'Show password').click();
  await expect(field(form, 'Password')).toHaveAttribute('type','text');
  await expect(field(form, 'Password')).toHaveValue(password);
  await action(form, 'Hide password').click();
  await expect(field(form, 'Password')).toHaveAttribute('type','password');
  await expect(field(form, 'Password')).toHaveValue(password);
});
```

## REQ-2.2.spec.ts

Source : `tests/REQ-2.2.spec.ts`

```typescript
import { test, expect, entry, action, field, region, suffix } from './helpers';
import { accounts, password } from './fixtures/data';

// requirement: REQ-2.2

test('REQ-2.2: Register and automatically sign in', async ({ page, browser }, info) => {
  await entry(page);
  await action(page.getByRole('banner'), 'Sign up').click();
  const form = region(page,'Sign up');
  await expect(page.getByRole('heading', {name:'Join Stack Overflow', exact:true})).toBeVisible();
  await expect(form).toContainText(/terms|TOS/i);
  await expect(form).toContainText(/privacy/i);
  const email = `new_stack_user+${suffix(info)}@example.com`;
  await field(form,'Email').fill(email);
  await field(form,'Password').fill(password);
  await action(form,'Sign up').click();
  await expect(action(page.getByRole('banner'),email)).toBeVisible();
  await expect(region(page,'Question feed')).toBeVisible();
});

test('REQ-2.2: Reject duplicate email', async ({ page, browser }, info) => {
  await entry(page);
  await action(page.getByRole('banner'), 'Sign up').click();
  const form = region(page,'Sign up');
  await field(form,'Email').fill(accounts.stack_user);
  await field(form,'Password').fill(password);
  await action(form,'Sign up').click();
  await expect(form.getByText('Email is already in use', {exact:true})).toBeVisible();
  await expect(form).toBeVisible();
  await expect(action(page.getByRole('banner'),'Stack User')).toHaveCount(0);
});

test('REQ-2.2: Reject weak password', async ({ page, browser }, info) => {
  await entry(page);
  await action(page.getByRole('banner'),'Sign up').click();
  const form = region(page,'Sign up');
  const email = `weak_password_candidate+${suffix(info)}@example.com`;
  await field(form,'Email').fill(email);
  await field(form,'Password').fill('short');
  await action(form,'Sign up').click();
  await expect(form).toContainText(/(?:minimum|at least) 8 characters/i);
  await expect(form).toBeVisible();
  await expect(action(page.getByRole('banner'),email)).toHaveCount(0);
});
```

## REQ-2.3.spec.ts

Source : `tests/REQ-2.3.spec.ts`

```typescript
import { test, expect, login, ownProfile, activity, action, region, profileNav, activityNav, output } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-2.3

test('REQ-2.3: View personal summary', async ({ page, browser }, info) => {
  await login(page,'stack_user');
  await ownProfile(page);
  await expect(action(profileNav(page),'Activity')).toBeVisible();
  await expect(action(activityNav(page),'Summary')).toHaveAttribute('aria-current','page');
  await expect(output(page,'Reputation')).toHaveText(/\d+/);
  await expect(region(page,'Badges')).toBeVisible();
  await expect(region(page,'Recent activity')).toBeVisible();
});
```

## REQ-2.4.spec.ts

Source : `tests/REQ-2.4.spec.ts`

```typescript
import { test, expect, login, ownProfile, action, field, region } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-2.4

test('REQ-2.4: Save and reopen public identity', async ({ page, browser }, info) => {
  await login(page,'profile_editor');
  await ownProfile(page);
  await action(page,'Edit profile').click();
  await expect(page.getByRole('heading',{name:'Edit your profile',exact:true})).toBeVisible();
  const initial: Record<string,string> = {'Display name':'Stack User','Full name':'Existing User','Location':'Beijing','Title':'Developer','About me':'Existing biography','Website':'https://example.org','X':'https://x.com/example','GitHub':'https://github.com/existing'};
  for (const [name,value] of Object.entries(initial)) await expect(field(page,name)).toHaveValue(value);
  const updates: Record<string,string> = {'Display name':'Stack User Updated','Full name':'Stack Overflow User','Location':'Shanghai','Title':'Backend Engineer','About me':'I enjoy building APIs and developer tooling for teams.','Website':'www.example.dev','GitHub':'github.com/example'};
  for (const [name,value] of Object.entries(updates)) await field(page,name).fill(value);
  await action(page,'Save and copy changes to all public communities').click();
  await expect(page.getByRole('status').filter({hasText:/success|saved|updated/i})).toBeVisible();
  for (const value of ['Stack User Updated','Shanghai','Backend Engineer',updates['About me']]) await expect(region(page,'Public profile').getByText(value,{exact:true})).toBeVisible();
  await action(page,'Edit profile').click();
  for (const [name,value] of Object.entries(updates)) {
    if (name === 'Website' || name === 'GitHub') {
      const normalized=(await field(page,name).inputValue()).replace(/^https?:\/\//,'').replace(/\/$/,'');
      expect(normalized).toBe(value);
    }
    else await expect(field(page,name)).toHaveValue(value);
  }
  await expect(field(page,'X')).toHaveValue(initial.X);
});
```

## REQ-2.5.spec.ts

Source : `tests/REQ-2.5.spec.ts`

```typescript
import { test, expect, entry, login, action, field, region } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-2.5

test('REQ-2.5: Move between login and registration', async ({ page, browser }, info) => {
  await entry(page); await action(page.getByRole('banner'),'Log in').click();
  await action(region(page,'Log in'),'Sign up').click();
  await expect(region(page,'Sign up')).toBeVisible();
  for (const name of ['Email','Password']) await expect(field(region(page,'Sign up'),name)).toBeVisible();
  await expect(action(region(page,'Sign up'),'Sign up')).toBeVisible();
  await expect(region(page,'Log in')).toHaveCount(0);
  await action(region(page,'Sign up'),'Log in').click();
  await expect(region(page,'Log in')).toBeVisible();
  for (const name of ['Email','Password']) await expect(field(region(page,'Log in'),name)).toBeVisible();
  await expect(region(page,'Sign up')).toHaveCount(0);
  await expect(action(page.getByRole('banner'),'Stack User')).toHaveCount(0);
});
```

## REQ-2.6.spec.ts

Source : `tests/REQ-2.6.spec.ts`

```typescript
import { test, expect, entry, action, field, region, suffix, freezeClock } from './helpers';
import { password } from './fixtures/data';

// requirement: REQ-2.6

test('REQ-2.6: Log in with UI-created credentials', async ({ page, browser, baseURL }, info) => {
  const email=`new_stack_user+${suffix(info)}@example.com`;
  await entry(page); await action(page.getByRole('banner'),'Sign up').click();
  await field(region(page,'Sign up'),'Email').fill(email);
  await field(region(page,'Sign up'),'Password').fill(password);
  await action(region(page,'Sign up'),'Sign up').click();
  await expect(action(page.getByRole('banner'),email)).toBeVisible();
  const context=await browser.newContext({baseURL,timezoneId:'UTC'});
  try {
   const fresh=await context.newPage(); await freezeClock(fresh,'2026-07-21T12:02:00Z');
   await entry(fresh); await expect(action(fresh.getByRole('banner'),email)).toHaveCount(0);
   await action(fresh.getByRole('banner'),'Log in').click();
   const form=region(fresh,'Log in');
   await field(form,'Email').fill(email); await field(form,'Password').fill(password);
   await action(form,'Log in').click();
   await expect(action(fresh.getByRole('banner'),email)).toBeVisible();
   await expect(region(fresh,'Question feed')).toBeVisible();
  } finally {await context.close();}
});
```

## REQ-3.1.spec.ts

Source : `tests/REQ-3.1.spec.ts`

```typescript
// requirement: REQ-3.1
import { test, expect, entry, action, mainNav, region, openQuestion, post } from './helpers';
import { retryTitle } from './fixtures/data';

test("REQ-3.1: Open public Questions listing", async ({ page }) => {
  await entry(page);
  await action(mainNav(page), 'Questions').click();
  await expect(region(page, 'Question feed')).toBeVisible();
  await expect(action(region(page, 'Question feed'), 'Ask Question')).toBeVisible();
});
```

## REQ-3.2.spec.ts

Source : `tests/REQ-3.2.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, post, comment, output, expectNumeric, numeric } from './helpers';
import { body, retryTitle } from './fixtures/data';

// requirement: REQ-3.2

test('REQ-3.2: Read a published question', async ({ page, browser }, info) => {
  await login(page,'stack_user');
  await openQuestion(page,retryTitle);
  await expect(page.getByRole('heading',{name:retryTitle,exact:true})).toBeVisible();
  for (const name of ['Asked','Modified','Viewed']) await expect(page.getByText(new RegExp(`^${name}`))).toBeVisible();
  await expect(post(page)).toContainText(body);
  for (const name of ['node.js','http','retry']) await expect(action(post(page),name)).toBeVisible();
  for (const name of ['Up vote','Down vote','Save','Timeline','Share','Edit','Follow']) await expect(action(post(page),name)).toBeVisible();
  await expectNumeric(post(page),'Score',7);
  await expect(output(page,'Asked')).toContainText(/2026-07-01|Jul(?:y)? 1,? 2026/);
  await expect(output(page,'Modified')).toContainText(/2026-07-10|Jul(?:y)? 10,? 2026/);
  expect(await numeric(page,'View count')).toBeGreaterThanOrEqual(42);
  const author = region(post(page),'Author');
  await expect(author).toContainText('Helpful User');
  await expect(author.getByRole('img')).toBeVisible();
  await expect(output(author,'Reputation')).toHaveText(/\d+/);
  await expect(author).toContainText(/badge/i);
  await expect(author).toContainText(/2026|Jul/);
  await expect(action(region(post(page),'Comments'),'Add a comment')).toBeVisible();
});
```

## REQ-3.3.spec.ts

Source : `tests/REQ-3.3.spec.ts`

```typescript
import { test, expect, login, activity, action, field, region, post, output, titleFor } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-3.3

test('REQ-3.3: Publish with preview and tags', async ({ page, browser }, info) => {
  await login(page,'question_creator');
  const title = titleFor(info,'How can I safely retry an idempotent HTTP request in Node.js without duplicating side effects?');
  await action(region(page,'Question feed'),'Ask Question').click();
  await field(page,'Title').fill(title);
  await expect(output(page,'Title character count')).toHaveText(String(title.length));
  await field(page,'Body').fill(`**Retry safety**\n\n${body}`);
  await expect(region(page,'Preview')).toContainText('Retry safety');
  await expect(region(page,'Preview')).toContainText(body);
  await field(page,'Tags').fill('node.js');
  for (const tag of ['node.js','http','retry']) await expect(region(page,'Suggestions').getByText(tag,{exact:true})).toBeVisible();
  await field(page,'Tags').fill('node.js,http,retry');
  await action(page,'Post Your Question').click();
  await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
  await expect(post(page)).toContainText(body);
  for (const tag of ['node.js','http','retry']) await expect(action(post(page),tag)).toBeVisible();
  const content = await activity(page,'Questions');
  await expect(action(content,title)).toBeVisible();
});

test('REQ-3.3: Reject missing required fields', async ({ page, browser }, info) => {
  await login(page,'question_creator');
  await action(region(page,'Question feed'),'Ask Question').click();
  await action(page,'Post Your Question').click();
  await expect(page.getByText('Title is required (minimum 15 characters)',{exact:true})).toBeVisible();
  await field(page,'Title').fill(titleFor(info,'How can I safely retry an HTTP request?'));
  await action(page,'Post Your Question').click();
  await expect(page.getByText('Question body is required (minimum 220 characters)',{exact:true})).toBeVisible();
  await field(page,'Body').fill(body);
  await action(page,'Post Your Question').click();
  await expect(page.getByText('Please add at least one tag',{exact:true})).toBeVisible();
  await expect(field(page,'Title')).toBeVisible();
  await expect(post(page)).toHaveCount(0);
});

test('REQ-3.3: Reject too-short title and body', async ({ page, browser }, info) => {
  await login(page,'question_creator');
  await action(region(page,'Question feed'),'Ask Question').click();
  await field(page,'Title').fill('12345678901234');
  await field(page,'Body').fill(body);
  await field(page,'Tags').fill('http');
  await action(page,'Post Your Question').click();
  await expect(page.getByText('Title is required (minimum 15 characters)',{exact:true})).toBeVisible();
  await field(page,'Title').fill(titleFor(info,'How can I safely retry an HTTP request?'));
  await field(page,'Body').fill('a'.repeat(219));
  await action(page,'Post Your Question').click();
  await expect(page.getByText('Question body is required (minimum 220 characters)',{exact:true})).toBeVisible();
  await expect(field(page,'Body')).toBeVisible();
  await expect(post(page)).toHaveCount(0);
});
```

## REQ-3.4.spec.ts

Source : `tests/REQ-3.4.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, region, post, createQuestion } from './helpers';
import { body } from './fixtures/data';

test('REQ-3.4: Save revision and summary', async ({ page, browser }, info) => {
  const title = await createQuestion(browser,info,'question_editor','SO Question Edit Save');
  await login(page,'question_editor');
  await openQuestion(page,title);
  await action(post(page),'Edit').click();
  const newTitle = `${title} clarified`, newBody = `${body} Include bounded retry budgets.`;
  await field(page,'Title').fill(newTitle);
  await field(page,'Body').fill(newBody);
  await field(page,'Tags').fill('http,retry');
  await field(page,'Edit Summary').fill('Fixed a typo in the second paragraph');
  await action(page,'Save edits').click();
  await expect(page.getByRole('heading',{name:newTitle,exact:true})).toBeVisible();
  await expect(post(page)).toContainText(newBody);
  await expect(post(page)).toContainText(/edited/i);
  await expect(action(post(page),'node.js')).toHaveCount(0);
  for (const tag of ['http','retry']) await expect(action(post(page),tag)).toBeVisible();
  await action(post(page),'Timeline').click();
  const history=region(page,'Revision history');
  await expect(history).toContainText('Fixed a typo in the second paragraph');
  await expect(history).toContainText(body);
  await expect(history).toContainText(newBody);
});
```

## REQ-3.5.spec.ts

Source : `tests/REQ-3.5.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, mainNav, post, createQuestion, confirmDeletion } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-3.5

test('REQ-3.5: Confirm own question deletion', async ({ page, browser }, info) => {
  const title = await createQuestion(browser,info,'question_deleter','SO Deletable Question');
  await login(page,'question_deleter');
  await openQuestion(page,title);
  await action(post(page),'Delete').click();
  await confirmDeletion(page);
  await expect(region(page,'Question feed')).toBeVisible();
  await expect(action(region(page,'Question feed'),retryTitle)).toBeVisible();
  await action(mainNav(page),'Questions').click();
  await expect(action(region(page,'Question feed'),title)).toHaveCount(0);
  const search=page.getByRole('banner').getByRole('searchbox',{name:'Search',exact:true});
  await search.fill(title); await search.press('Enter');
  await expect(action(region(page,'Search results'),title)).toHaveCount(0);
});
```

## REQ-3.6.spec.ts

Source : `tests/REQ-3.6.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, post, numeric, expectNumeric } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-3.6

test('REQ-3.6: Apply and remove question upvote', async ({ page, browser }, info) => {
  await login(page,'question_upvoter');
  await openQuestion(page,'SO Upvote Question');
  const author=region(post(page),'Author'), reputation=await numeric(author,'Reputation');
  await expectNumeric(post(page),'Score',7);
  await action(post(page),'Up vote').click();
  await expectNumeric(post(page),'Score',8);
  await expect(action(post(page),'Up vote')).toHaveAttribute('aria-pressed','true');
  await expectNumeric(author,'Reputation',reputation+10);
  await page.reload();
  await expectNumeric(post(page),'Score',8);
  await expect(action(post(page),'Up vote')).toHaveAttribute('aria-pressed','true');
  await expectNumeric(region(post(page),'Author'),'Reputation',reputation+10);
  await action(post(page),'Up vote').click();
  await expectNumeric(post(page),'Score',7);
  await expect(action(post(page),'Up vote')).toHaveAttribute('aria-pressed','false');
  await expectNumeric(region(post(page),'Author'),'Reputation',reputation);
});
```

## REQ-3.7.spec.ts

Source : `tests/REQ-3.7.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, post, numeric, expectNumeric } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-3.7

test('REQ-3.7: Apply question downvote', async ({ page, browser }, info) => {
  await login(page,'question_downvoter');
  await openQuestion(page,'SO Downvote Question');
  const author=region(post(page),'Author'), reputation=await numeric(author,'Reputation');
  await expectNumeric(post(page),'Score',3);
  await action(post(page),'Down vote').click();
  await expectNumeric(post(page),'Score',2);
  await expect(action(post(page),'Down vote')).toHaveAttribute('aria-pressed','true');
  await expectNumeric(author,'Reputation',reputation-2);
});
```

## REQ-3.8.spec.ts

Source : `tests/REQ-3.8.spec.ts`

```typescript
import { test, expect, login, activity, action, post, titleFor, composeQuestion } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-3.8

test('REQ-3.8: Follow an owned question to its detail', async ({ page, browser }, info) => {
  await login(page,'question_creator');
  const title=titleFor(info,'SO Activity Question Navigation'); await composeQuestion(page,title);
  const content=await activity(page,'Questions'); await action(content,title).click();
  await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
  await expect(post(page)).toContainText(body);
  for (const tag of ['node.js','http','retry']) await expect(action(post(page),tag)).toBeVisible();
});
```

## REQ-3.9.spec.ts

Source : `tests/REQ-3.9.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, region, post, createQuestion, asUser } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-3.9

test('REQ-3.9: Read saved revision as another user', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_editor','SO Persisted Question Revision');
  await login(page,'question_editor'); await openQuestion(page,title); await action(post(page),'Edit').click();
  const revised=`${title} clarified`, text=`${body} Use a bounded retry budget.`;
  await field(page,'Title').fill(revised); await field(page,'Body').fill(text); await field(page,'Tags').fill('http,retry');
  await field(page,'Edit Summary').fill('Documented bounded retry budget.'); await action(page,'Save edits').click();
  await expect(page.getByRole('heading',{name:revised,exact:true})).toBeVisible();
  await asUser(browser,'stack_user',async visitor => {
   await openQuestion(visitor,revised); await visitor.reload(); await expect(post(visitor)).toContainText(text);
   for (const tag of ['http','retry']) await expect(action(post(visitor),tag)).toBeVisible();
   await expect(action(post(visitor),'node.js')).toHaveCount(0);
   await action(post(visitor),'Timeline').click();
   await expect(region(visitor,'Revision history')).toContainText('Documented bounded retry budget.');
  });
});
```

## REQ-3.10.spec.ts

Source : `tests/REQ-3.10.spec.ts`

```typescript
import { test, expect, login, openQuestion, post, createQuestion, noUsableAction } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-3.10

test('REQ-3.10: Prevent non-owner question deletion', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_deleter','SO Ownership Protected Question');
  await login(page,'stack_user'); await openQuestion(page,title);
  await noUsableAction(post(page),'Delete'); await expect(post(page)).toContainText(body);
  await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
  await expect(page.getByRole('dialog',{name:'Confirm deletion',exact:true})).toHaveCount(0);
});
```

## REQ-4.1.spec.ts

Source : `tests/REQ-4.1.spec.ts`

```typescript
import { test, expect, login, openQuestion, activity, action, field, answer, output, publishAnswer, createQuestion } from './helpers';
import { answerBody } from './fixtures/data';

// requirement: REQ-4.1

test('REQ-4.1: Publish and discover own answer', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Submission Question');
  await login(page,'answer_submitter'); await openQuestion(page,title);
  await expect(field(page,'Your Answer')).toBeVisible();
  await publishAnswer(page);
  await expect(answer(page,'Stack User')).toContainText(answerBody);
  await page.reload();
  await expect(answer(page,'Stack User')).toContainText(answerBody);
  const content=await activity(page,'Answers');
  await expect(action(content,title)).toBeVisible();
  await expect(content).toContainText(answerBody);
});
```

## REQ-4.2.spec.ts

Source : `tests/REQ-4.2.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, post, answer, createQuestion, createAnswer, numeric, expectNumeric } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-4.2

test('REQ-4.2: Apply and remove answer upvote', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Voting Question');
  await createAnswer(browser,title);
  await login(page,'answer_voter'); await openQuestion(page,title);
  const target=answer(page), author=region(target,'Author');
  const reputation=await numeric(author,'Reputation'), questionScore=await numeric(post(page),'Score');
  await expectNumeric(target,'Score',0);
  await action(target,'Up vote').click();
  await expectNumeric(target,'Score',1);
  await expect(action(target,'Up vote')).toHaveAttribute('aria-pressed','true');
  await expectNumeric(author,'Reputation',reputation+10);
  await expectNumeric(post(page),'Score',questionScore);
  await action(target,'Up vote').click();
  await expectNumeric(target,'Score',0);
  await expect(action(target,'Up vote')).toHaveAttribute('aria-pressed','false');
  await expectNumeric(author,'Reputation',reputation);
  await expectNumeric(post(page),'Score',questionScore);
});
```

## REQ-4.3.spec.ts

Source : `tests/REQ-4.3.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, region, answer, createQuestion, createAnswer, noUsableAction } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-4.3

test('REQ-4.3: Accept and replace definitive solution', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'answer_accept_owner','SO Accepted Answer Question');
  await createAnswer(browser,title); await createAnswer(browser,title,'answer_submitter','Use a bounded retry budget with diagnostics.');
  await login(page,'answer_accept_owner'); await openQuestion(page,title);
  await action(answer(page),'Accept answer').click();
  await expect(action(answer(page),'Accepted answer')).toBeVisible();
  await page.reload();
  await expect(action(answer(page),'Accepted answer')).toBeVisible();
  await action(answer(page,'Stack User'),'Accept answer').click();
  await expect(action(region(page,'Answers'),'Accepted answer')).toHaveCount(1);
  await expect(action(answer(page,'Stack User'),'Accepted answer')).toBeVisible();
  await expect(action(answer(page),'Accepted answer')).toHaveCount(0);
});

test('REQ-4.3: Prevent non-owner acceptance', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'answer_accept_owner','SO Accepted Answer Question');
  await createAnswer(browser,title);
  await login(page,'answer_voter'); await openQuestion(page,title);
  await noUsableAction(answer(page),'Accept answer');
  await expect(action(region(page,'Answers'),'Accepted answer')).toHaveCount(0);
});
```

## REQ-4.4.spec.ts

Source : `tests/REQ-4.4.spec.ts`

```typescript
import { test, expect, entry, openQuestion, region, answer, output, beforeText } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-4.4

test('REQ-4.4: Select highest-score ordering', async ({ page, browser }, info) => {
  await entry(page); await openQuestion(page,'SO Answer Sorting Question');
  const sort=page.getByRole('combobox',{name:'Sorted by',exact:true});
  await expect(sort.getByRole('option')).toHaveText(['Highest score','Trending','Date modified']);
  await beforeText(region(page,'Answers'),'Recent answer: log each retry attempt.','Highest score answer: use bounded retries.');
  await sort.selectOption({label:'Highest score'});
  await expect(output(page,'Answer count')).toHaveText('2');
  await beforeText(region(page,'Answers'),'Highest score answer: use bounded retries.','Recent answer: log each retry attempt.');
});
```

## REQ-4.5.spec.ts

Source : `tests/REQ-4.5.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, region, answer, createQuestion, createAnswer } from './helpers';
import { body, answerBody } from './fixtures/data';

// requirement: REQ-4.5

test('REQ-4.5: Record same-body answer revision', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Successful Answer Edit Question');
  await createAnswer(browser,title,'answer_edit_user');
  await login(page,'answer_edit_user'); await openQuestion(page,title);
  await action(answer(page,'Stack User'),'Edit').click();
  await expect(field(page,'Body')).toHaveValue(answerBody);
  await field(page,'Body').fill(answerBody);
  await field(page,'Edit Summary').fill('Clarified retry safety.');
  await action(page,'Save edits').click();
  await expect(answer(page,'Stack User')).toContainText(answerBody);
  await expect(answer(page,'Stack User')).toContainText(/edited/i);
  await action(answer(page,'Stack User'),'Timeline').click();
  await expect(region(page,'Revision history')).toContainText('Clarified retry safety.');
});

test('REQ-4.5: Reject empty answer edit', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Validation Question');
  await createAnswer(browser,title,'answer_validation_user');
  await login(page,'answer_validation_user'); await openQuestion(page,title);
  await action(answer(page,'Stack User'),'Edit').click();
  await field(page,'Body').fill(''); await action(page,'Save edits').click();
  await expect(page.getByText('Body cannot be empty',{exact:true})).toBeVisible();
  await expect(field(page,'Body')).toBeVisible();
  await action(page,'Cancel').click();
  await expect(answer(page,'Stack User')).toContainText(answerBody);
});

test('REQ-4.5: Cancel answer edit', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Validation Question');
  await createAnswer(browser,title,'answer_validation_user');
  await login(page,'answer_validation_user'); await openQuestion(page,title);
  await action(answer(page,'Stack User'),'Edit').click();
  await field(page,'Body').fill('Unsaved answer edit draft.'); await action(page,'Cancel').click();
  await expect(field(page,'Body')).toHaveCount(0);
  await expect(answer(page,'Stack User')).toContainText(answerBody);
  await expect(answer(page,'Stack User')).not.toContainText('Unsaved answer edit draft.');
});
```

## REQ-4.6.spec.ts

Source : `tests/REQ-4.6.spec.ts`

```typescript
import { test, expect, login, openQuestion, ownProfile, action, region, answer, output, asUser, createQuestion, createAnswer, numeric, expectNumeric, confirmDeletion } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-4.6

test('REQ-4.6: Delete answer and reverse vote reputation', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Delete Question');
  const text='This answer is reserved for the answer deletion scenario.';
  await createAnswer(browser,title,'answer_delete_user',text);
  let reputation=0;
  await asUser(browser,'answer_voter',async voter => {
    await openQuestion(voter,title);
    reputation=await numeric(region(answer(voter,'Stack User'),'Author'),'Reputation');
    await action(answer(voter,'Stack User'),'Up vote').click();
    await expectNumeric(region(answer(voter,'Stack User'),'Author'),'Reputation',reputation+10);
  });
  await login(page,'answer_delete_user'); await openQuestion(page,title);
  await action(answer(page,'Stack User'),'Delete').click(); await confirmDeletion(page);
  await expect(region(page,'Answers').getByText(text,{exact:true})).toHaveCount(0);
  await expect(output(page,'Answer count')).toHaveText('0');
  await ownProfile(page); await expectNumeric(page,'Reputation',reputation);
  await asUser(browser,'stack_user',async visitor => {
   await openQuestion(visitor,title);
   await expect(region(visitor,'Answers').getByText(text,{exact:true})).toHaveCount(0);
   await expect(output(visitor,'Answer count')).toHaveText('0');
  });
});
```

## REQ-4.7.spec.ts

Source : `tests/REQ-4.7.spec.ts`

```typescript
import { test, expect, entry, openQuestion, region, answer, output, beforeText } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-4.7

test('REQ-4.7: Switch to latest-modified answers', async ({ page, browser }, info) => {
  await entry(page); await openQuestion(page,'SO Answer Sorting Question');
  const sort=page.getByRole('combobox',{name:'Sorted by',exact:true});
  await sort.selectOption({label:'Highest score'});
  await beforeText(region(page,'Answers'),'Highest score answer: use bounded retries.','Recent answer: log each retry attempt.');
  await sort.selectOption({label:'Date modified'});
  await beforeText(region(page,'Answers'),'Recent answer: log each retry attempt.','Highest score answer: use bounded retries.');
  await expect(output(page,'Answer count')).toHaveText('2');
  await expect(page.getByRole('heading',{name:'SO Answer Sorting Question',exact:true})).toBeVisible();
});
```

## REQ-4.8.spec.ts

Source : `tests/REQ-4.8.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, region, answer, createQuestion, createAnswer, asUser } from './helpers';
import { answerBody } from './fixtures/data';

// requirement: REQ-4.8

test('REQ-4.8: Publish an actual answer correction', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Changed Answer Revision');
  await createAnswer(browser,title,'answer_edit_user');
  await login(page,'answer_edit_user'); await openQuestion(page,title);
  await action(answer(page,'Stack User'),'Edit').click();
  const revised='Use bounded exponential backoff, an idempotency key, and a deadline so retries remain safe and observable.';
  await field(page,'Body').fill(revised); await field(page,'Edit Summary').fill('Added deadline guidance.');
  await action(page,'Save edits').click();
  await expect(answer(page,'Stack User')).toContainText(revised);
  await asUser(browser,'stack_user',async visitor => {
   await openQuestion(visitor,title); await visitor.reload();
   await expect(answer(visitor,'Stack User')).toContainText(revised);
   await expect(answer(visitor,'Stack User')).not.toContainText(answerBody);
   await expect(answer(visitor,'Stack User')).toContainText(/edited/i);
   await action(answer(visitor,'Stack User'),'Timeline').click();
   await expect(region(visitor,'Revision history')).toContainText('Added deadline guidance.');
  });
});
```

## REQ-4.9.spec.ts

Source : `tests/REQ-4.9.spec.ts`

```typescript
import { test, expect, login, openQuestion, answer, output, createQuestion, createAnswer, noUsableAction } from './helpers';
import { answerBody } from './fixtures/data';

// requirement: REQ-4.9

test('REQ-4.9: Prevent non-owner answer deletion', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Protected Answer Ownership');
  await createAnswer(browser,title); await login(page,'answer_voter'); await openQuestion(page,title);
  await noUsableAction(answer(page),'Delete'); await expect(answer(page)).toContainText(answerBody);
  await expect(output(page,'Answer count')).toHaveText('1');
});
```

## REQ-4.10.spec.ts

Source : `tests/REQ-4.10.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, answer, createQuestion, createAnswer, asUser, noUsableAction } from './helpers';
import { answerBody } from './fixtures/data';

// requirement: REQ-4.10

test('REQ-4.10: Keep the accepted solution protected', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'answer_accept_owner','SO Protected Accepted Answer');
  await createAnswer(browser,title,'answer_delete_user');
  await asUser(browser,'answer_accept_owner',async owner => {
   await openQuestion(owner,title); await action(answer(owner,'Stack User'),'Accept answer').click();
   await expect(action(answer(owner,'Stack User'),'Accepted answer')).toBeVisible();
  });
  await login(page,'answer_delete_user'); await openQuestion(page,title);
  await expect(action(answer(page,'Stack User'),'Accepted answer')).toBeVisible();
  await noUsableAction(answer(page,'Stack User'),'Delete');
  await expect(answer(page,'Stack User')).toContainText(answerBody);
});
```

## REQ-5.1.spec.ts

Source : `tests/REQ-5.1.spec.ts`

```typescript
// requirement: REQ-5.1
import { test, expect, entry, action, mainNav, region, openQuestion, post } from './helpers';
import { retryTitle } from './fixtures/data';

test("REQ-5.1: Open a question comment thread", async ({ page }) => {
  await entry(page);
  await openQuestion(page, retryTitle);
  await expect(region(post(page), 'Comments')).toBeVisible();
  await expect(action(region(post(page), 'Comments'), 'Add a comment')).toBeVisible();
});
```

## REQ-5.2.spec.ts

Source : `tests/REQ-5.2.spec.ts`

```typescript
import { test, expect, login, openQuestion, post, comment, publishComment, createQuestion } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.2

test('REQ-5.2: Publish a question comment', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Question Comment Question');
  await login(page,'question_comment_user'); await openQuestion(page,title);
  await publishComment(post(page));
  await expect(comment(post(page))).toContainText('Stack User');
  await expect(comment(post(page))).toContainText(/2026|ago|just now/);
  await page.reload(); await expect(comment(post(page))).toBeVisible();
});
```

## REQ-5.3.spec.ts

Source : `tests/REQ-5.3.spec.ts`

```typescript
import { test, expect, entry, openQuestion, action, region, post, comment, beforeText } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.3

test('REQ-5.3: Reveal the complete comment thread', async ({ page, browser }, info) => {
  await entry(page); await openQuestion(page,'SO Expanded Comment Question');
  for (let i=1;i<=5;i++) await expect(comment(post(page),`Retry discussion comment ${i}`)).toBeVisible();
  for (let i=6;i<=7;i++) await expect(comment(post(page),`Retry discussion comment ${i}`)).not.toBeVisible();
  await action(region(post(page),'Comments'),'Show 2 more comments').click();
  for (let i=1;i<=7;i++) await expect(comment(post(page),`Retry discussion comment ${i}`)).toBeVisible();
  for (let i=1;i<7;i++) await beforeText(region(post(page),'Comments'),`Retry discussion comment ${i}`,`Retry discussion comment ${i+1}`);
});
```

## REQ-5.4.spec.ts

Source : `tests/REQ-5.4.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, post, comment, noUsableAction } from './helpers';
import { commentBody } from './fixtures/data';

// requirement: REQ-5.4

test('REQ-5.4: Save comment within five minutes', async ({ page, browser }, info) => {
  await login(page,'comment_edit_user'); await openQuestion(page,'SO Comment Edit Question');
  const original=comment(post(page));
  await action(original,'Edit').click();
  await expect(field(original,'Comment')).toHaveValue(commentBody);
  await field(original,'Comment').fill('Can you share a minimal retry example?');
  await field(original,'Comment').press('Enter');
  await expect(comment(post(page),'Can you share a minimal retry example?')).toContainText(/edited/i);
  await expect(comment(post(page))).toHaveCount(0);
});
```

## REQ-5.5.spec.ts

Source : `tests/REQ-5.5.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, post, comment, createQuestion, createComment } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-5.5

test('REQ-5.5: Remove comment without confirmation', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Comment Delete Question');
  await createComment(browser,title,'comment_delete_user');
  await login(page,'comment_delete_user'); await openQuestion(page,title);
  await action(comment(post(page)),'Delete').click();
  await expect(comment(post(page))).toHaveCount(0);
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await expect(page.getByRole('heading',{name:title,exact:true})).toBeVisible();
});
```

## REQ-5.6.spec.ts

Source : `tests/REQ-5.6.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, post, comment, expectNumeric } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.6

test('REQ-5.6: Apply and remove a helpful-comment vote', async ({ page, browser }, info) => {
  await login(page,'comment_vote_user'); await openQuestion(page,'SO Comment Vote Question');
  const target=comment(post(page));
  await expect(action(target,'Down vote')).toHaveCount(0);
  await expectNumeric(target,'Comment votes',1);
  await action(target,'Up vote').click();
  await expectNumeric(target,'Comment votes',2);
  await expect(action(target,'Up vote')).toHaveAttribute('aria-pressed','true');
  await action(target,'Up vote').click();
  await expectNumeric(target,'Comment votes',1);
  await expect(action(target,'Up vote')).toHaveAttribute('aria-pressed','false');
});
```

## REQ-5.7.spec.ts

Source : `tests/REQ-5.7.spec.ts`

```typescript
import { test, expect, login, openQuestion, post, answer, comment, publishComment, createQuestion, createAnswer } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.7

test('REQ-5.7: Publish in the answer thread', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Answer Comment Question');
  await createAnswer(browser,title);
  await login(page,'answer_comment_user'); await openQuestion(page,title);
  await publishComment(answer(page));
  await expect(comment(answer(page))).toContainText('Stack User');
  await expect(comment(answer(page))).toContainText(/2026|ago|just now/);
  await expect(comment(post(page))).toHaveCount(0);
  await page.reload();
});
```

## REQ-5.8.spec.ts

Source : `tests/REQ-5.8.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, region, post, comment, createQuestion, createComment } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.8

test('REQ-5.8: Attach a nested reply to its parent', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Comment Reply Question');
  await createComment(browser,title,'helpful_user');
  await login(page,'comment_reply_user'); await openQuestion(page,title);
  const parent=comment(post(page));
  await expect(parent).toContainText('Helpful User');
  await action(parent,'Reply').click();
  await field(parent,'Reply').fill('Thanks, I will add the retry case.');
  await action(parent,'Add Reply').click();
  await expect(region(parent,'Replies')).toContainText('Thanks, I will add the retry case.');
  await expect(region(parent,'Replies')).toContainText('@Helpful User');
  await page.reload();
  await expect(region(comment(post(page)),'Replies')).toContainText('Thanks, I will add the retry case.');
});
```

## REQ-5.9.spec.ts

Source : `tests/REQ-5.9.spec.ts`

```typescript
import { test, expect, login, openQuestion, post, comment, createQuestion, createComment, noUsableAction } from './helpers';
import { commentBody } from './fixtures/data';

// requirement: REQ-5.9

test('REQ-5.9: Refuse another user comment maintenance', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Protected Comment Ownership');
  await createComment(browser,title,'helpful_user'); await login(page,'stack_user'); await openQuestion(page,title);
  const target=comment(post(page));
  await noUsableAction(target,'Edit'); await noUsableAction(target,'Delete');
  await expect(target).toContainText(commentBody); await expect(target).toContainText('Helpful User');
});
```

## REQ-5.10.spec.ts

Source : `tests/REQ-5.10.spec.ts`

```typescript
import { test, expect, login, openQuestion, action, field, post, answer, comment, createQuestion, createAnswer, createComment } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-5.10

test('REQ-5.10: Preserve question and answer thread boundaries', async ({ page, browser }, info) => {
  const title=await createQuestion(browser,info,'question_creator','SO Separate Comment Threads');
  await createAnswer(browser,title); await createComment(browser,title,'question_comment_user');
  await login(page,'answer_comment_user'); await openQuestion(page,title);
  const text='Please explain the retry deadline.';
  await action(answer(page),'Add a comment').click(); await field(answer(page),'Comment').fill(text); await field(answer(page),'Comment').press('Enter');
  await expect(comment(answer(page),text)).toBeVisible(); await page.reload();
  await expect(comment(post(page))).toContainText('Stack User');
  await expect(comment(post(page),text)).toHaveCount(0);
  await expect(comment(answer(page),text)).toContainText('Stack User');
  await expect(comment(answer(page))).toHaveCount(0);
});
```

## REQ-6.1.spec.ts

Source : `tests/REQ-6.1.spec.ts`

```typescript
import { test, expect, entry, action, region, mainNav, numeric } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-6.1

test('REQ-6.1: Browse popular tags and python questions', async ({ page, browser }, info) => {
  await entry(page); await action(mainNav(page),'Tags').click();
  const catalog=region(page,'Tags');
  for (const [name,count] of [['python',20],['javascript',15],['node.js',10],['http',8],['retry',5]] as const) {
   const tag=region(catalog,`Tag ${name}`);
   await expect(action(tag,name)).toBeVisible();
   await expect(tag).toContainText(`${name} programming questions`);
   expect(await numeric(tag,'Question count')).toBeGreaterThanOrEqual(count);
  }
  const counts: number[] = [];
  for (const tag of await catalog.getByRole('region',{name:/^Tag /}).all()) counts.push(await numeric(tag,'Question count'));
  expect(counts.length).toBeGreaterThanOrEqual(5);
  expect(counts).toEqual([...counts].sort((a,b)=>b-a));
  await expect(action(catalog,'Next page')).toBeVisible();
  await action(region(catalog,'Tag python'),'python').click();
  await expect(region(page,'Python tag')).toContainText('python programming questions');
  await expect(region(page,'Related tags')).toBeVisible();
  const feed=region(page,'Question feed');
  await expect(action(feed,'SO Python Unanswered Recent')).toBeVisible();
  await expect(action(feed,'SO Python Answered Active')).toBeVisible();
  await expect(action(feed,retryTitle)).toHaveCount(0);
  const summaries=feed.getByRole('region',{name:/^Question /});
  expect(await summaries.count()).toBeGreaterThan(0);
  for (const summary of await summaries.all()) await expect(action(summary,'python')).toBeVisible();
});
```

## REQ-6.2.spec.ts

Source : `tests/REQ-6.2.spec.ts`

```typescript
import { test, expect, login, action, region, mainNav } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-6.2

test('REQ-6.2: Toggle python watch preference', async ({ page, browser }, info) => {
  await login(page,'tag_watcher');
  await action(mainNav(page),'Tags').click();
  await action(region(region(page,'Tags'),'Tag python'),'python').click();
  await action(region(page,'Python tag'),'Watch tag').click();
  await expect(action(region(page,'Python tag'),'Unwatch tag')).toBeVisible();
  await action(mainNav(page),'Questions').click(); await page.reload();
  await expect(action(region(page,'Watched tags'),'python')).toBeVisible();
  await action(region(page,'Watched tags'),'python').click();
  await action(region(page,'Python tag'),'Unwatch tag').click();
  await expect(action(region(page,'Python tag'),'Watch tag')).toBeVisible();
  await action(mainNav(page),'Questions').click();
  await expect(action(region(page,'Watched tags'),'python')).toHaveCount(0);
});
```

## REQ-6.3.spec.ts

Source : `tests/REQ-6.3.spec.ts`

```typescript
import { test, expect, entry, action, region } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-6.3

test('REQ-6.3: Suggest and search react state', async ({ page, browser }, info) => {
  await entry(page);
  const search=page.getByRole('banner').getByRole('searchbox',{name:'Search',exact:true});
  await search.fill('react state');
  await expect(action(region(page,'Search suggestions'),'How does React state update?')).toBeVisible();
  await search.press('Enter');
  await expect(action(region(page,'Search results'),'How does React state update?')).toBeVisible();
  for (const title of [retryTitle,'SO Python Unanswered Recent','SO Python Answered Active']) await expect(action(region(page,'Search results'),title)).toHaveCount(0);
});
```

## REQ-6.4.spec.ts

Source : `tests/REQ-6.4.spec.ts`

```typescript
import { test, expect, entry, action, region, mainNav, beforeText } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-6.4

test('REQ-6.4: Switch newest and active ordering', async ({ page, browser }, info) => {
  await entry(page); await action(mainNav(page),'Questions').click();
  const feed=region(page,'Question feed');
  await action(feed,'Newest').click();
  await expect(action(feed,'Newest')).toHaveAttribute('aria-pressed','true');
  await beforeText(feed,'SO Python Unanswered Recent','SO Python Answered Active');
  await action(feed,'Active').click();
  await expect(action(feed,'Active')).toHaveAttribute('aria-pressed','true');
  await beforeText(feed,'SO Python Answered Active','SO Python Unanswered Recent');
});
```

## REQ-6.5.spec.ts

Source : `tests/REQ-6.5.spec.ts`

```typescript
import { test, expect, login, action, field, region, mainNav, output, titleFor } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-6.5

test('REQ-6.5: Save and reapply python unanswered criteria', async ({ page, browser }, info) => {
  await login(page,'filter_user'); await action(mainNav(page),'Questions').click();
  await action(page,'Filter').click();
  const panel=region(page,'Filter panel');
  await panel.getByRole('checkbox',{name:'Unanswered',exact:true}).check();
  await panel.getByRole('combobox',{name:'Sort',exact:true}).selectOption({label:'Newest'});
  await field(panel,'Tags').fill('python');
  await expect(panel.getByRole('checkbox',{name:'Unanswered',exact:true})).toBeChecked();
  await expect(panel.getByRole('combobox',{name:'Sort',exact:true}).getByRole('option',{selected:true})).toHaveText('Newest');
  await expect(field(panel,'Tags')).toHaveValue('python');
  await action(panel,'Save custom filter').click();
  const dialog=page.getByRole('dialog',{name:'Save custom filter',exact:true});
  await expect(dialog).toBeVisible();
  const name=titleFor(info,'Python unanswered filter');
  await field(dialog,'Filter title').fill(name); await action(dialog,'Save filter').click();
  const assertResults=async () => {
   const feed=region(page,'Question feed');
   await expect(action(feed,'SO Python Unanswered Recent')).toBeVisible();
   for (const title of ['SO Python Answered Active',retryTitle,'How does React state update?']) await expect(action(feed,title)).toHaveCount(0);
   const summaries=feed.getByRole('region',{name:/^Question /});
   for (const summary of await summaries.all()) {
    await expect(action(summary,'python')).toBeVisible();
    await expect(output(summary,'Answer count')).toHaveText('0');
   }
  };
  await assertResults();
  await action(mainNav(page),'Home').click(); await page.reload();
  await action(region(page,'Saved filters'),name).click();
  await assertResults();
  await action(page,'Filter').click();
  await expect(panel.getByRole('checkbox',{name:'Unanswered',exact:true})).toBeChecked();
  await expect(field(panel,'Tags')).toHaveValue('python');
  await expect(panel.getByRole('combobox',{name:'Sort',exact:true}).getByRole('option',{selected:true})).toHaveText('Newest');
});
```

## REQ-6.6.spec.ts

Source : `tests/REQ-6.6.spec.ts`

```typescript
import { test, expect, entry, action, region, mainNav, post } from './helpers';
import { body } from './fixtures/data';

// requirement: REQ-6.6

test('REQ-6.6: Follow a python question from tag discovery', async ({ page, browser }, info) => {
  await entry(page); await action(mainNav(page),'Tags').click();
  await action(region(region(page,'Tags'),'Tag python'),'python').click();
  await action(region(page,'Question feed'),'SO Python Unanswered Recent').click();
  await expect(page.getByRole('heading',{name:'SO Python Unanswered Recent',exact:true})).toBeVisible();
  await expect(post(page)).toContainText(body); await expect(action(post(page),'python')).toBeVisible();
  await expect(action(page.getByRole('banner'),'Log in')).toBeVisible();
});
```

## REQ-6.7.spec.ts

Source : `tests/REQ-6.7.spec.ts`

```typescript
import { test, expect, login, action, field, region, mainNav, titleFor, asUser } from './helpers';
import { accounts } from './fixtures/data';

// requirement: REQ-6.7

test('REQ-6.7: Isolate custom filters between accounts', async ({ page, browser }, info) => {
  await login(page,'filter_user'); await action(mainNav(page),'Questions').click(); await action(page,'Filter').click();
  const panel=region(page,'Filter panel'); await panel.getByRole('checkbox',{name:'Unanswered',exact:true}).check();
  await panel.getByRole('combobox',{name:'Sort',exact:true}).selectOption({label:'Newest'}); await field(panel,'Tags').fill('python');
  await action(panel,'Save custom filter').click(); const dialog=page.getByRole('dialog',{name:'Save custom filter',exact:true});
  const name=titleFor(info,'Python unanswered filter'); await field(dialog,'Filter title').fill(name); await action(dialog,'Save filter').click();
  await expect(action(region(page,'Saved filters'),name)).toBeVisible();
  await asUser(browser,'stack_user',async other => {
   await action(mainNav(other),'Questions').click(); await expect(action(region(other,'Saved filters'),name)).toHaveCount(0);
  });
  await page.reload(); await expect(action(region(page,'Saved filters'),name)).toBeVisible();
  await action(region(page,'Saved filters'),name).click();
});
```

## REQ-6.8.spec.ts

Source : `tests/REQ-6.8.spec.ts`

```typescript
import { test, expect, login, action, region, mainNav, asUser } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-6.8

test('REQ-6.8: Isolate tag watch preferences', async ({ page, browser }, info) => {
  await login(page,'tag_watcher'); await action(mainNav(page),'Tags').click();
  await action(region(region(page,'Tags'),'Tag python'),'python').click(); await action(region(page,'Python tag'),'Watch tag').click();
  await expect(action(region(page,'Python tag'),'Unwatch tag')).toBeVisible();
  await asUser(browser,'stack_user',async other => {
   await action(mainNav(other),'Questions').click(); await expect(action(region(other,'Watched tags'),'python')).toHaveCount(0);
   await action(mainNav(other),'Tags').click(); await action(region(region(other,'Tags'),'Tag python'),'python').click();
   await expect(action(region(other,'Python tag'),'Watch tag')).toBeVisible(); await expect(action(region(other,'Python tag'),'Unwatch tag')).toHaveCount(0);
  });
  await expect(action(region(page,'Python tag'),'Unwatch tag')).toBeVisible(); await action(region(page,'Python tag'),'Unwatch tag').click();
  await expect(action(region(page,'Python tag'),'Watch tag')).toBeVisible();
});
```

## REQ-7.1.spec.ts

Source : `tests/REQ-7.1.spec.ts`

```typescript
import { test, expect, login, ownProfile, action, region, profileNav, answer, beforeText } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-7.1

test('REQ-7.1: Inspect reputation contributions', async ({ page, browser }, info) => {
  await login(page,'activity_user'); await ownProfile(page);
  await action(profileNav(page),'Reputation').click();
  const history=region(page,'Reputation history');
  for (const text of ['answer upvoted','question upvoted','+10','+5']) await expect(history).toContainText(text);
  for (const title of ['How does React state update?','SO Activity Owned Question']) await expect(action(history,title)).toBeVisible();
  await beforeText(history,'answer upvoted','question upvoted');
});
```

## REQ-7.2.spec.ts

Source : `tests/REQ-7.2.spec.ts`

```typescript
import { test, expect, login, ownProfile, region, output } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-7.2

test('REQ-7.2: Display seeded Teacher achievement', async ({ page, browser }, info) => {
  await login(page,'badge_user'); await ownProfile(page);
  await expect(region(page,'Badges')).toContainText('Teacher');
  await expect(output(page,'badge notification')).toContainText('Teacher');
  await expect(output(page,'badge notification')).toContainText(/earned|award/i);
});
```

## REQ-7.3.spec.ts

Source : `tests/REQ-7.3.spec.ts`

```typescript
import { test, expect, entry, action, region, answer, output } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-7.3

test('REQ-7.3: Read categorized badges', async ({ page, browser }, info) => {
  await entry(page); await action(page,'Badges').click();
  const catalog=region(page,'Badge catalog');
  for (const category of ['Gold','Silver','Bronze']) await expect(region(catalog,category)).toBeVisible();
  for (const [category,name,description,count] of [['Gold','Great Answer','Recognizes a great answer',2],['Silver','Good Answer','Recognizes a good answer',3],['Bronze','Teacher','Recognizes a helpful first answer',5]] as const) {
   const group=region(catalog,category);
   await expect(group).toContainText(name); await expect(group).toContainText(description);
   await expect(output(group,`Earn count ${name}`)).toHaveText(String(count));
  }
});
```

## REQ-7.4.spec.ts

Source : `tests/REQ-7.4.spec.ts`

```typescript
import { test, expect, entry, login, ownProfile, activity, action, region, mainNav, profileNav, activityNav, answer, output, noUsableAction } from './helpers';
import { retryTitle } from './fixtures/data';

// requirement: REQ-7.4

test('REQ-7.4: Navigate answers and questions activity', async ({ page, browser }, info) => {
  await login(page,'activity_user'); await ownProfile(page); await action(profileNav(page),'Activity').click();
  for (const name of ['Summary','Answers','Questions','Tags','Articles','Badges','Following','Bounties','Reputation','All actions','Responses','Votes']) await expect(action(activityNav(page),name)).toBeVisible();
  await action(activityNav(page),'Answers').click();
  const content=region(page,'Activity content');
  await expect(action(activityNav(page),'Answers')).toHaveAttribute('aria-current','page');
  for (const name of ['Score','Activity','Newest','Next page']) await expect(action(content,name)).toBeVisible();
  await expect(action(content,'How does React state update?')).toBeVisible();
  await expect(content).toContainText('Batch state updates safely.');
  await expect(content.getByText('Accepted answer',{exact:true})).toBeVisible();
  await action(activityNav(page),'Questions').click();
  await expect(action(activityNav(page),'Questions')).toHaveAttribute('aria-current','page');
  await expect(action(content,'SO Activity Owned Question')).toBeVisible();
  for (const [name,value] of [['Score','3'],['Answer count','1'],['View count','11']]) await expect(output(content,name)).toHaveText(value);
});

test('REQ-7.4: Read responses and private votes', async ({ page, browser }, info) => {
  await login(page,'activity_user'); const content=await activity(page,'Responses');
  await expect(content).toContainText('Check the state updater callback.');
  await expect(action(content,'How does React state update?')).toBeVisible();
  await action(activityNav(page),'Votes').click();
  await expect(content).toContainText(/upvote/i);
  await expect(action(content,retryTitle)).toBeVisible();
  await action(activityNav(page),'Reputation').click();
  for (const text of ['answer upvoted','question upvoted','+10','+5']) await expect(content).toContainText(text);
});

test('REQ-7.4: Protect private voting history', async ({ page, browser }, info) => {
  await entry(page); await action(mainNav(page),'Users').click();
  await action(region(page,'Users'),'Stack User activity_user@example.com').click();
  await action(profileNav(page),'Activity').click();
  await noUsableAction(activityNav(page),'Votes');
  await expect(region(page,'Activity content')).not.toContainText(retryTitle);
  await expect(profileNav(page)).toBeVisible();
});
```

## REQ-7.5.spec.ts

Source : `tests/REQ-7.5.spec.ts`

```typescript
import { test, expect, login, activity, action, answer } from './helpers';
import {  } from './fixtures/data';

// requirement: REQ-7.5

test('REQ-7.5: Follow an activity answer to its parent', async ({ page, browser }, info) => {
  await login(page,'activity_user'); const content=await activity(page,'Answers');
  await action(content,'How does React state update?').click();
  await expect(page.getByRole('heading',{name:'How does React state update?',exact:true})).toBeVisible();
  await expect(answer(page,'Stack User')).toContainText('Batch state updates safely.');
  await expect(action(answer(page,'Stack User'),'Accepted answer')).toBeVisible();
});
```
