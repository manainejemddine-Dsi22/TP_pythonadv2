
import asyncio
from crawl4ai import AsyncWebCrawler


async def main():
    
    async with AsyncWebCrawler() as crawler:

        print("Crawling https://ai.pydantic.dev/ ...")
        result = await crawler.arun(
            url="https://ai.pydantic.dev/",
        )

        if result.success:
            print(f"\n✅ Crawl successful!")
            print(f"   URL     : {result.url}")
            print(f"   Markdown length: {len(result.markdown)} characters")
            print("\n--- First 2000 characters of Markdown output ---\n")
            print(result.markdown[:2000])
        else:
            print(f"❌ Crawl failed: {result.error_message}")


if __name__ == "__main__":
    asyncio.run(main())
