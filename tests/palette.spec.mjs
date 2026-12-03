import { expect, test } from "@playwright/test";
import { pathToFileURL } from "node:url";

const hexCode = /^#[0-9A-F]{6}$/;

function lightness(hex) {
  const values = [1, 3, 5].map(offset => Number.parseInt(hex.slice(offset, offset + 2), 16));
  return (Math.max(...values) + Math.min(...values)) / 510;
}

async function requestPalette(page, action) {
  const response = page.waitForResponse(response =>
    new URL(response.url()).pathname === "/api/palette" && response.ok()
  );
  await action();
  const result = await (await response).json();
  await expect(page.locator("#swatches .hex")).toHaveText(result.colors);
  return result.colors;
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => { Math.random = () => 0.5; });
  await page.goto("/");
});

test("TC-01 creates a new palette of five colors", async ({ page }, testInfo) => {
  const codes = page.locator("#swatches .hex");
  await expect(codes).toHaveCount(5);
  const initial = await codes.allTextContents();
  await requestPalette(page, () => page.getByRole("button", { name: "Новая палитра" }).click());
  await expect(page.getByRole("status")).toHaveText("Новая палитра готова.");
  const updated = await codes.allTextContents();
  expect(updated).toHaveLength(5);
  expect(new Set(updated).size).toBe(5);
  expect(updated.every(code => hexCode.test(code))).toBe(true);
  expect(updated).not.toEqual(initial);
  await page.screenshot({ path: testInfo.outputPath("palette.png"), fullPage: true, animations: "disabled" });
});

test("TC-02 applies the chosen palette style", async ({ page }) => {
  const codes = page.locator("#swatches .hex");
  const style = page.getByLabel("Стиль");
  await expect(style).toHaveValue("balanced");
  await requestPalette(page, () => style.selectOption("soft"));
  await expect(style).toHaveValue("soft");
  const soft = await codes.allTextContents();
  expect(soft).toHaveLength(5);
  expect(soft.every(code => lightness(code) > 0.65)).toBe(true);
  await requestPalette(page, () => style.selectOption("bright"));
  const bright = await codes.allTextContents();
  expect(bright).toHaveLength(5);
  expect(lightness(bright[0])).toBeLessThan(0.45);
  expect(bright).not.toEqual(soft);
  await requestPalette(page, () => page.getByRole("button", { name: "Новая палитра" }).click());
  await expect(style).toHaveValue("bright");
  expect(await codes.allTextContents()).not.toEqual(bright);
});

test("TC-03 copies an individual HEX code to the clipboard", async ({ page }) => {
  const swatch = page.locator("#swatches .swatch").first();
  const hex = await swatch.locator(".hex").textContent();
  expect(hex).toMatch(hexCode);
  await swatch.click();
  await expect(page.getByRole("status")).toHaveText("Скопирован цвет " + hex);
  await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toBe(hex);
});

test("TC-04 copies all five current HEX codes in order", async ({ page }) => {
  const codes = page.locator("#swatches .hex");
  await page.getByRole("button", { name: "Скопировать все" }).click();
  await expect(page.getByRole("status")).toHaveText("Пять HEX-кодов скопированы.");
  const initial = (await codes.allTextContents()).join(", ");
  await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toBe(initial);
  await requestPalette(page, () => page.getByRole("button", { name: "Новая палитра" }).click());
  await page.getByRole("button", { name: "Скопировать все" }).click();
  const updated = await codes.allTextContents();
  expect(updated).toHaveLength(5);
  const result = updated.join(", ");
  expect(result).not.toBe(initial);
  await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toBe(result);
});

test("TC-05 opens the downloaded standalone HTML offline", async ({ page, browser }, testInfo) => {
  const downloadEvent = page.waitForEvent("download");
  await page.getByRole("link", { name: "Скачать HTML" }).click();
  const download = await downloadEvent;
  expect(download.suggestedFilename()).toBe("palette.html");
  const target = testInfo.outputPath("palette.html");
  await download.saveAs(target);

  const context = await browser.newContext();
  try {
    await context.route(/^https?:\/\//, route => route.abort());
    const localPage = await context.newPage();
    await localPage.goto(pathToFileURL(target).href);
    await expect(localPage).toHaveTitle("Конструктор палитр");
    const codes = localPage.locator("#swatches .hex");
    await expect(codes).toHaveCount(5);
    const initial = await codes.allTextContents();
    await localPage.getByRole("button", { name: "Новая палитра" }).click();
    await expect(localPage.getByRole("status")).toHaveText("Новая палитра готова.");
    expect(await codes.allTextContents()).not.toEqual(initial);
  } finally {
    await context.close();
  }
});
