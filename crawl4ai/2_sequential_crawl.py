
import asyncio
import requests
from typing import List
from xml.etree import ElementTree

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator


def get_pydantic_ai_docs_urls() -> List[str]:
    """
    Fetches all page URLs from the Pydantic AI documentation sitemap.
    Uses https://ai.pydantic.dev/sitemap.xml

    Returns:
        List[str]: List of page URLs found in the sitemap.
    """
    sitemap_url = "https://ai.pydantic.dev/sitemap.xml"
    try:
        response = requests.get(sitemap_url)
        response.raise_for_status()

       
        root = ElementTree.fromstring(response.content)

       
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [loc.text for loc in root.findall('.//ns:loc', namespace)]

        return urls
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return []


async def crawl_sequential(urls: List[str]) -> None:
    """
    Crawls a list of URLs sequentially, reusing the same browser session
    across all requests for better performance.
    """
    print("\n=== Sequential Crawling with Session Reuse ===")

  
    browser_config = BrowserConfig(
        headless=True,
        extra_args=[
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )

  
    crawl_config = CrawlerRunConfig(
        markdown_generator=DefaultMarkdownGenerator()
    )


    crawler = AsyncWebCrawler(config=browser_config)
    await crawler.start()

    try:
        session_id = "session1" 
        for i, url in enumerate(urls, start=1):
            result = await crawler.arun(
                url=url,
                config=crawl_config,
                session_id=session_id,
            )

            if result.success:
                md_length = len(result.markdown.raw_markdown)
                print(f"[{i:>3}/{len(urls)}] ✅ {url}  (markdown: {md_length} chars)")
            else:
                print(f"[{i:>3}/{len(urls)}] ❌ {url}  Error: {result.error_message}")

    finally:
       
        await crawler.close()
        print("\nBrowser closed. Sequential crawl complete.")


async def main():
    urls = get_pydantic_ai_docs_urls()

    if not urls:
        print("No URLs found in the sitemap. Exiting.")
        return

    print(f"Found {len(urls)} URLs to crawl from sitemap.")
    await crawl_sequential(urls)


if __name__ == "__main__":
    asyncio.run(main())
