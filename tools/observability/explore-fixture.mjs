// Local synthetic plugin usability check. S2 operator ingress acceptance is a later task.
import assert from 'node:assert/strict';
const [modulePath, baseUrl, screenshot] = process.argv.slice(2);
const { chromium } = await import(modulePath);
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage();
  await page.goto(`${baseUrl}/login`);
  await page.getByPlaceholder('email or username').fill('admin');
  await page.getByPlaceholder('password', { exact: true }).fill(process.env.M014_FIXTURE_PASSWORD);
  await page.getByRole('button', { name: 'Log in', exact: true }).click();
  await page.waitForURL(url => !url.pathname.endsWith('/login'));
  const panes = {
    fixture: {
      datasource: 'victorialogs',
      queries: [{ refId: 'A', datasource: { type: 'victoriametrics-logs-datasource', uid: 'victorialogs' },
        expr: `correlation_id:"${process.env.M014_FIXTURE_CORRELATION}"`, queryType: 'instant', editorMode: 'code' }],
      range: { from: 'now-15m', to: 'now' },
    },
  };
  const responsePromise = page.waitForResponse(async response => {
    if (!response.url().includes('/api/ds/query') || !response.ok()) return false;
    return (await response.text()).includes(process.env.M014_FIXTURE_CORRELATION);
  }, { timeout: 60000 });
  await page.goto(`${baseUrl}/explore?schemaVersion=1&panes=${encodeURIComponent(JSON.stringify(panes))}&orgId=1`);
  await responsePromise;
  assert.ok((await page.locator('body').innerText()).includes('Explore'));
  await page.screenshot({ path: screenshot, fullPage: true });
  console.log('Authenticated Explore executed the correlated query successfully');
} finally {
  await browser.close();
}
