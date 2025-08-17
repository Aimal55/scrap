import asyncio
from playwright.async_api import async_playwright
import sys, os

if os.name == 'nt':
    sys.stdout.reconfigure(encoding='utf-8')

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
        print(" Waiting for group content to load...")
        await page.wait_for_timeout(10000)

        # Scroll to load more posts
        for _ in range(3):
            await page.mouse.wheel(0, 3000)
            await page.wait_for_timeout(5000)

        posts = await page.locator("div[role='feed'] > div").all()
        print(f" Found {len(posts)} post containers.")

        for i, post in enumerate(posts):
            print(f"\nPost #{i+1}")

            try:
                # USER
                user_anchor = post.locator("h2 a[href*='/user/']")
                user_name = "Not found"
                user_href = "Not found"
                if await user_anchor.count() > 0:
                    user_name = (await user_anchor.first.text_content()).strip()
                    user_href = await user_anchor.first.get_attribute("href")

                # POST CONTENT: only inside html-div
                content_container = post.locator("div.html-div")
                post_text_blocks = content_container.locator("div[dir='auto'][style*='text-align']")

                post_lines = []
                count = await post_text_blocks.count()
                for j in range(count):
                    text = await post_text_blocks.nth(j).text_content()
                    if text:
                        post_lines.append(text.strip())

                full_post_text = "\n".join(post_lines) if post_lines else "No post text"

                print(" User:", user_name)
                print(" Profile:", f"https://facebook.com{user_href}" if user_href != "Not found" else "Not found")
                print(" Post Text:\n", full_post_text)

            except Exception as e:
                print(f" Skipping post #{i+1} due to error: {e}")

        await context.close()

asyncio.run(main())
