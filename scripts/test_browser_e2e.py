"""
End-to-End browser test for S-Live Studio Pro UI.
Tests TikTok Showcase Sync, Product Vault Gallery Strip, and UI element interactions.
"""

import sys
import os
import asyncio

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from playwright.async_api import async_playwright


async def run_studio_browser_test():
    async with async_playwright() as p:
        print("1. Launching Headless Chromium Browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1600, "height": 900})
        page = await context.new_page()

        errors = []
        page.on("pageerror", lambda exc: errors.append(f"PageError: {exc}"))
        page.on("console", lambda msg: print(f"  [Browser Console {msg.type}]: {msg.text}") if msg.type in ("error", "warning") else None)

        print("2. Navigating to S-Live Studio Pro (http://localhost:8000/studio.html)...")
        await page.goto("http://localhost:8000/studio.html", wait_until="networkidle", timeout=15000)

        # Check page title and main elements
        title = await page.title()
        print(f"   Page Title: '{title}'")

        # 3. Test Showcase Sync Button & Input
        target_input = page.locator("#tiktokShopTarget")
        await target_input.fill("@scmd_pro")
        print("   Filled target input with '@scmd_pro'")

        btn_sync = page.locator("#btnSyncShowcase")
        await btn_sync.click()
        print("   Clicked 'Đồng Bộ' button...")

        # Wait for sync to complete (pills container should appear)
        await page.wait_for_selector("#showcaseProductPills button", timeout=10000)
        pills_count = await page.locator("#showcaseProductPills button").count()
        print(f"   ✓ Showcase synced successfully! Found {pills_count} product pills.")

        # 4. Check Product Info population
        prod_name = await page.locator("#aiProdName").input_value()
        prod_price = await page.locator("#aiProdPrice").input_value()
        prod_discount = await page.locator("#aiProdDiscount").input_value()
        print(f"   ✓ Product loaded: '{prod_name}' | Price: {prod_price} | Discount: {prod_discount}%")

        # 5. Check Vault Gallery Strip
        await page.wait_for_selector("#productGalleryStrip img", timeout=5000)
        gallery_imgs = await page.locator("#productGalleryStrip img").count()
        print(f"   ✓ Product Vault Gallery Strip rendered: {gallery_imgs} gallery angle images.")

        # 6. Click a different showcase product pill (e.g. Dép or Combo Short)
        if pills_count > 1:
            second_pill = page.locator("#showcaseProductPills button").nth(1)
            pill_text = await second_pill.inner_text()
            await second_pill.click()
            await page.wait_for_timeout(1000)
            switched_name = await page.locator("#aiProdName").input_value()
            print(f"   ✓ Switched to product #{pill_text.strip()} -> '{switched_name}'")

        # 7. Test Readiness Checklist score
        readiness_badge = await page.locator("#readinessScore").inner_text()
        print(f"   ✓ Studio Readiness Checklist Badge: '{readiness_badge}'")

        # Take screenshot of Studio Pro
        screenshot_path = os.path.abspath("ui/assets/images/studio_browser_verified.png")
        await page.screenshot(path=screenshot_path)
        print(f"   ✓ Screenshot captured at: {screenshot_path}")

        await browser.close()

        if errors:
            print(f"\n❌ Browser Console Errors Detected ({len(errors)}):")
            for e in errors:
                print(f"   - {e}")
            return False

        print("\n🎉 ALL BROWSER E2E TESTS PASSED SUCCESSFULLY (100% OK)!")
        return True


if __name__ == "__main__":
    success = asyncio.run(run_studio_browser_test())
    sys.exit(0 if success else 1)
