import asyncio
from playwright.async_api import async_playwright
import json
import os

SESSION_FILE = "facebook_session.json"
USER_DATA_DIR = "chromium_user_data"

async def main():
    async with async_playwright() as p:
        # Launch Chromium with persistent context to retain full session (cookies, localStorage, etc.)
        context = await p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
            slow_mo=50,
        )

        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://www.facebook.com")

        print(" Please log in manually in the opened browser window...")

        # Wait until you're redirected after login
        await page.wait_for_url("https://www.facebook.com/*", timeout=0)

        # Optional: wait for session to fully settle
        await page.wait_for_timeout(20000)

        # Save session storage state (for backup or reuse in headless mode)
        storage = await context.storage_state()
        with open(SESSION_FILE, "w") as f:
            json.dump(storage, f, indent=2)

        print(f"Facebook session saved to {SESSION_FILE}")
        await context.close()

asyncio.run(main())
