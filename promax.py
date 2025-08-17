import asyncio
from playwright.async_api import async_playwright

USER_DATA_DIR = "chromium_user_data"
GROUP_URL = "https://www.facebook.com/groups/agenticly"

async def main():
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False
        )
        page = context.pages[0] if context.pages else await context.new_page()

        await page.goto(GROUP_URL)
        print("⏳ Waiting for group posts to load...")
        await page.wait_for_timeout(8000)

        # Scroll down to load more posts
        for _ in range(2):
            await page.mouse.wheel(0, 2500)
            await page.wait_for_timeout(4000)

        # Select all post containers
        post_selector = "div.xdj266r.x14z9mp.xat24cr.x1lziwak.xexx8yu.xyri2b.x18d9i69.x1c1uobl"
        posts = await page.locator(post_selector).all()

        print(f"✅ Found {len(posts)} post containers")

        for i, post in enumerate(posts):
            print(f"\n🔹 Post #{i + 1}")

            # USER
            user_anchor = post.locator("h2 a[href*='/user/']")
            user_name = await user_anchor.first.text_content() if await user_anchor.count() > 0 else "User not found"
            user_href = await user_anchor.first.get_attribute("href") if await user_anchor.count() > 0 else "Link not found"

            # CONTENT
            content_div = post.locator("div[dir='auto'][style*='text-align']")
            post_text = await content_div.first.text_content() if await content_div.count() > 0 else "No content"

            print("👤 User:", user_name.strip())
            print("🔗 Profile URL:", f"https://facebook.com{user_href}" if user_href != "Link not found" else "Not found")
            print("📝 Post Content:", post_text.strip())

        await context.close()

asyncio.run(main())
