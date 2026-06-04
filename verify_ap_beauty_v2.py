import asyncio
from playwright.async_api import async_playwright
import os
import http.server
import socketserver
import threading

PORT = 8001

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

def start_server():
    with socketserver.TCPServer(("", PORT), QuietHandler) as httpd:
        httpd.serve_forever()

async def verify():
    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()

    # Give server time to start
    await asyncio.sleep(2)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        page = await context.new_page()

        await page.goto(f'http://localhost:{PORT}/index.html')

        # Verify title
        title = await page.title()
        print(f"Title: {title}")

        # Verify Mobile Menu on small screen
        await page.set_viewport_size({'width': 375, 'height': 667})
        await asyncio.sleep(1)
        menu_toggle = await page.query_selector('#mobile-menu')
        is_visible = await menu_toggle.is_visible()
        print(f"Mobile menu toggle visible: {is_visible}")

        # Take mobile screenshot
        os.makedirs('verification/screenshots', exist_ok=True)
        await page.screenshot(path='verification/screenshots/mobile_view.png')

        # Open Impressum
        await page.click('#show-impressum')
        await asyncio.sleep(1)
        impressum = await page.query_selector('#impressum-modal')
        impressum_display = await impressum.evaluate('el => window.getComputedStyle(el).display')
        print(f"Impressum modal display: {impressum_display}")
        await page.screenshot(path='verification/screenshots/impressum_open.png')

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify())
