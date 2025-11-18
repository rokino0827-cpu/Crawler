"""
Twitter 爬虫 - 快速入门版

最简单的方式爬取 Twitter 话题帖子
运行前提: 需要先手动登录 Twitter 一次
"""

import asyncio
import json
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, VirtualScrollConfig, JsonCssExtractionStrategy, CacheMode


async def crawl_twitter_topic(topic: str = "AI", max_scroll: int = 5):
    """
    爬取 Twitter 话题的简化版本

    参数:
        topic: 要搜索的话题关键词
        max_scroll: 滚动次数(每次约加载10条推文)
    """

    # 步骤 1: 配置浏览器使用持久化 Profile (保持登录状态)
    profile_path = Path.home() / ".crawl4ai" / "twitter_profile"

    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=False,  # 首次运行必须是 False,以便手动登录
        user_data_dir=str(profile_path),
        use_persistent_context=True,
        viewport={"width": 1280, "height": 1024}
    )

    # 步骤 2: 配置虚拟滚动(加载更多推文)
    scroll_config = VirtualScrollConfig(
        container_selector='[data-testid="primaryColumn"]',
        scroll_count=max_scroll,
        scroll_by="container_height",
        wait_after_scroll=2.0
    )

    # 步骤 3: 配置推文数据提取
    extraction_schema = {
        "name": "Tweets",
        "baseSelector": 'article[data-testid="tweet"]',
        "fields": [
            {"name": "author", "selector": '[data-testid="User-Name"] span', "type": "text"},
            {"name": "text", "selector": '[data-testid="tweetText"]', "type": "text"},
            {"name": "time", "selector": "time", "type": "attribute", "attribute": "datetime"},
            {"name": "likes", "selector": '[data-testid="like"] span', "type": "text"},
        ]
    }

    crawl_config = CrawlerRunConfig(
        virtual_scroll_config=scroll_config,
        extraction_strategy=JsonCssExtractionStrategy(extraction_schema),
        cache_mode=CacheMode.BYPASS,
        wait_until="networkidle"
    )

    # 步骤 4: 开始爬取
    search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

    print(f"🐦 正在爬取话题: {topic}")
    print(f"📍 URL: {search_url}\n")
    print("⚠️  首次运行提示:")
    print("   - 浏览器将打开 Twitter")
    print("   - 请手动登录您的账号")
    print("   - 登录后程序会自动继续\n")

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=search_url, config=crawl_config)

        if result.success:
            tweets = json.loads(result.extracted_content)
            print(f"✅ 成功提取 {len(tweets)} 条推文!\n")

            # 显示前 3 条
            for i, tweet in enumerate(tweets[:3], 1):
                print(f"推文 {i}:")
                print(f"  作者: {tweet.get('author', 'N/A')}")
                print(f"  内容: {tweet.get('text', 'N/A')[:80]}...")
                print(f"  点赞: {tweet.get('likes', '0')}\n")

            # 保存到文件
            filename = f"tweets_{topic}.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(tweets, f, ensure_ascii=False, indent=2)
            print(f"💾 所有推文已保存至: {filename}")

            return tweets
        else:
            print(f"❌ 爬取失败: {result.error_message}")
            return None


if __name__ == "__main__":
    # 修改这里的话题
    TOPIC = "Python"

    # 运行爬虫
    asyncio.run(crawl_twitter_topic(TOPIC, max_scroll=3))
