import { test, expect } from '@playwright/test';
const widths = [320, 375, 390, 768, 1024, 1440, 1920, 2560];
test('mobile navigation, layout, and local navigation targets', async ({ page }) => {
  await page.goto('./');
  await page.evaluate(() => document.fonts.ready);
  for (const width of widths) {
    await page.setViewportSize({ width, height: 900 });
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), { message: `${width}px` }).toBe(true);
  }
  await page.setViewportSize({ width: 390, height: 844 });
  const menu = page.locator('.menu-button');
  await menu.click(); await expect(menu).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Escape'); await expect(menu).toHaveAttribute('aria-expanded', 'false');
  const broken = await page.locator('a[href^="#"]').evaluateAll(anchors => anchors.map(a => a.getAttribute('href')).filter(h => h && h !== '#' && !document.getElementById(h.slice(1))));
  expect(broken).toEqual([]);
});
test('keyboard gallery, selection, booking date guard and local download', async ({ page }) => {
  const errors = [], writes = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (r.method() === 'POST') writes.push(r.url()); });
  await page.goto('./');
  const gallery = page.locator('.lookbook');
  const first = await gallery.locator('h3').innerText();
  await gallery.focus(); await page.keyboard.press('ArrowRight');
  await expect(gallery.locator('h3')).not.toHaveText(first);
  await gallery.getByRole('button', { name: /Выбрать направление/ }).click();
  const dialog = page.locator('dialog[open]');
  await expect(dialog.locator('select[name=service]')).toHaveValue('ritual');
  const date = dialog.locator('[name=date]'); const start = await date.inputValue();
  await date.fill('2000-01-01'); expect(await date.evaluate(e => e.validity.valid)).toBe(false);
  await date.fill(start); await dialog.locator('form button').last().click();
  await expect(dialog.locator('.receipt')).toBeVisible();
  const file = page.waitForEvent('download'); await dialog.getByRole('button', { name: /Скачать/ }).click();
  expect((await file).suggestedFilename()).toMatch(/\.txt$/);
  await dialog.getByRole('button', { name: /Изменить/ }).click(); await expect(dialog.locator('form')).toBeVisible();
  await page.keyboard.press('Escape'); expect(writes).toEqual([]); expect(errors).toEqual([]);
});
test('when WebGL is disabled the actual chair poster remains', async ({ page }) => {
  await page.addInitScript(() => { const native = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function(type,...args) {return /webgl/i.test(type) ? null : native.call(this,type,...args);}; });
  await page.goto('./'); await page.locator('#chair-activate').click();
  await expect(page.locator('#chair-status')).toContainText('недоступно');
  await expect(page.locator('#chair-stage img')).toBeVisible();
});
