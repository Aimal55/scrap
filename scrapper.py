import asyncio
from playwright.async_api import async_playwright

USER_DATA_DIR = "chromium_user_data"
GROUP_URL = "https://www.facebook.com/groups/agenticly"

async def scrape_facebook_group():
    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=False,
        )
        page = context.pages[0] if context.pages else await context.new_page()

        await page.goto(GROUP_URL)
        print("Waiting for group content to load...")
        await page.wait_for_timeout(8000)

        # Scroll to load more posts (optional)
        for _ in range(2):
            await page.mouse.wheel(0, 3000)
            await page.wait_for_timeout(4000)

        # Locate post containers
        posts = await page.locator("div[role='feed'] > div").all()
        print(f" Found {len(posts)} posts")

        for i, post in enumerate(posts):
            try:
                # Extract user name and profile link
                user_anchor = post.locator("h2 a").first
                user_name = await user_anchor.text_content()
                user_href = await user_anchor.get_attribute("href")

                # Extract post text
                post_block = post.locator("div[dir='auto'][style*='text-align']")
                post_text = await post_block.text_content()

                print(f"\n Post #{i+1}")
                print(f" User: {user_name.strip()}")
                print(f" Profile: https://facebook.com{user_href}")
                print(f"Text: {post_text.strip() if post_text else 'No text'}")

            except Exception as e:
                print(f" Skipping post #{i+1} due to: {e}")

        await context.close()

asyncio.run(scrape_facebook_group())
