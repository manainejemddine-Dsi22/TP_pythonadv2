# 3_parallel_crawl.py
# Crawl4AI Lab — Part 3: FAST Parallel Page Crawling
#
# Processes multiple URLs concurrently in batches.
# Tracks memory usage with psutil to ensure stable performance.
#
# Install:
#   pip install -U crawl4ai requests psutil
#   crawl4ai-setup

import os
import sys
import asyncio
import requests
import psutil
from typing import List
from xml.etree import ElementTree

from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

# ── Output directory (saves crawled markdown files here) ─────────────────────
__location__ = os.path.dirname(os.path.abspath(__file__))
__output__ = os.path.join(__location__, "output")
os.makedirs(__output__, exist_ok=True)

# Append parent directory to system path (as per course instructions)
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(parent_dir)


def get_pydantic_ai_docs_urls() -> List[str]:
    """
    Fetches all page URLs from the Pydantic AI documentation sitemap.
    Uses https://ai.pydantic.dev/sitemap.xml

    Returns:
        List[str]: List of page URLs.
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


async def crawl_parallel(urls: List[str], max_concurrent: int = 3) -> None:
    """
    Crawls a list of URLs in parallel batches.

    Args:
        urls:           List of URLs to crawl.
        max_concurrent: Number of URLs to process simultaneously per batch.
    """
    print("\n=== Parallel Crawling with Browser Reuse + Memory Check ===")

    # Track peak memory usage across all tasks
    peak_memory = 0
    process = psutil.Process(os.getpid())

    def log_memory(prefix: str = "") -> None:
        nonlocal peak_memory
        current_mem = process.memory_info().rss  # bytes
        if current_mem > peak_memory:
            peak_memory = current_mem
        print(
            f"{prefix} "
            f"Current Memory: {current_mem // (1024 * 1024)} MB  |  "
            f"Peak: {peak_memory // (1024 * 1024)} MB"
        )

    # Minimal browser config for speed & low memory
    browser_config = BrowserConfig(
        headless=True,
        verbose=False,
        extra_args=[
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--no-sandbox",
        ],
    )

    # Bypass cache so every page is freshly fetched
    crawl_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)

    # Create and start the crawler
    crawler = AsyncWebCrawler(config=browser_config)
    await crawler.start()

    try:
        success_count = 0
        fail_count = 0
        total_batches = (len(urls) + max_concurrent - 1) // max_concurrent

        # Process URLs in batches of max_concurrent
        for i in range(0, len(urls), max_concurrent):
            batch = urls[i: i + max_concurrent]
            batch_num = i // max_concurrent + 1
            tasks = []

            for j, url in enumerate(batch):
                # Unique session ID per concurrent sub-task
                session_id = f"parallel_session_{i + j}"
                task = crawler.arun(url=url, config=crawl_config, session_id=session_id)
                tasks.append(task)

            log_memory(prefix=f"[Batch {batch_num}/{total_batches}] Before:")

            # Run all tasks in the batch concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)

            log_memory(prefix=f"[Batch {batch_num}/{total_batches}] After: ")

            # Process results
            for url, result in zip(batch, results):
                if isinstance(result, Exception):
                    print(f"  ❌ Error crawling {url}: {result}")
                    fail_count += 1
                elif result.success:
                    print(f"  ✅ {url}")
                    success_count += 1

                    # Optionally save markdown to output folder
                    safe_name = url.replace("https://", "").replace("/", "_").strip("_")
                    out_path = os.path.join(__output__, f"{safe_name}.md")
                    with open(out_path, "w", encoding="utf-8") as f:
                        f.write(result.markdown if isinstance(result.markdown, str)
                                else result.markdown.raw_markdown)
                else:
                    print(f"  ❌ Failed: {url}")
                    fail_count += 1

        # Summary
        print(f"\n{'='*50}")
        print(f"Summary:")
        print(f"  ✅ Successfully crawled : {success_count}")
        print(f"  ❌ Failed               : {fail_count}")
        print(f"  📄 Output saved to      : {__output__}/")

    finally:
        print("\nClosing crawler...")
        await crawler.close()
        log_memory(prefix="Final:")
        print(f"\nPeak memory usage: {peak_memory // (1024 * 1024)} MB")


async def main():
    urls = get_pydantic_ai_docs_urls()

    if not urls:
        print("No URLs found in the sitemap. Exiting.")
        return

    print(f"Found {len(urls)} URLs to crawl from sitemap.")
    # max_concurrent=10 for maximum speed (adjust down if memory is limited)
    await crawl_parallel(urls, max_concurrent=10)


if __name__ == "__main__":
    asyncio.run(main())
