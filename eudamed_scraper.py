import asyncio
import logging
from playwright.async_api import async_playwright

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("eudamed_scraper")


async def search_eudamed_by_udidi(udidi: str, timeout_ms: int = 25000) -> dict:
    """Effettua lo scraping del portale EUDAMED per cercare il dispositivo tramite UDI-DI / GTIN."""
    target_url = "https://ec.europa.eu/tools/eudamed/#/screen/search-device"

    async with async_playwright() as p:
        # Argomenti ottimizzati per l'ambiente Linux/Streamlit Cloud
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--no-zygote",
                "--single-process",
            ],
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            locale="en-US",
        )
        page = await context.new_page()

        try:
            logger.info(f"Navigazione verso EUDAMED: {target_url}")
            await page.goto(
                target_url, wait_until="networkidle", timeout=timeout_ms
            )

            try:
                accept_cookies = page.locator(
                    "a:has-text('Accept all cookies'), button:has-text('Accept all cookies')"
                )
                if await accept_cookies.count() > 0:
                    await accept_cookies.first.click()
            except Exception:
                pass

            await page.wait_for_selector("input", timeout=15000)

            input_selector = "input[name*='primaryDi'], input[id*='primaryDi'], input[ng-model*='primaryDi'], input[placeholder*='UDI']"

            input_field = page.locator(input_selector).first
            if not await input_field.is_visible():
                input_field = page.locator("form input[type='text']").first

            await input_field.click()
            await input_field.fill(udidi)

            search_btn = page.locator(
                "button[type='submit'], button:has-text('Search')"
            ).first
            await search_btn.click()

            await page.wait_for_timeout(3000)

            no_results = page.locator(
                "text='No result found', text='No data available', .no-results-found"
            )
            if (
                await no_results.count() > 0
                and await no_results.first.is_visible()
            ):
                await browser.close()
                return {
                    "success": False,
                    "query_udidi": udidi,
                    "error": "Nessun dispositivo trovato per l'UDI-DI specificato.",
                }

            row = page.locator("tbody tr, .eudamed-card").first
            if await row.count() == 0:
                await page.wait_for_selector("tbody tr", timeout=8000)

            trade_name = (
                await page.locator(
                    "td.column-tradeName, .device-name, td:nth-child(2)"
                )
                .first.inner_text()
                if await page.locator("td").count() > 0
                else "Non disponibile"
            )
            manufacturer = (
                await page.locator(
                    "td.column-manufacturer, td:nth-child(3)"
                )
                .first.inner_text()
                if await page.locator("td").count() > 0
                else "Non disponibile"
            )
            basic_udi = (
                await page.locator("td.column-basicUdi, td:nth-child(1)")
                .first.inner_text()
                if await page.locator("td").count() > 0
                else "Non disponibile"
            )

            await browser.close()

            return {
                "success": True,
                "query_udidi": udidi,
                "trade_name": trade_name.strip(),
                "manufacturer": manufacturer.strip(),
                "basic_udi_di": basic_udi.strip(),
                "status": "Registrato su EUDAMED",
            }

        except Exception as e:
            await browser.close()
            logger.error(f"Errore durante lo scraping: {str(e)}")
            return {
                "success": False,
                "query_udidi": udidi,
                "error": "Timeout o errore nell'interazione con il portale EUDAMED.",
                "details": str(e),
            }
