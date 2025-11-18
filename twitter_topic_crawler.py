"""
Twitter/X 话题爬取示例

功能:
- 爬取 X (Twitter) 上特定话题的帖子
- 支持虚拟滚动加载更多内容
- 提取帖子的文本、作者、时间等信息
- 支持会话保持和 Cookie 管理

注意:
- 需要先手动登录 Twitter 并保存 Cookie
- 或使用浏览器 Profile 保持登录状态
"""

import asyncio
import json
import os
from pathlib import Path
from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    CacheMode,
    VirtualScrollConfig,
    JsonCssExtractionStrategy,
)

# ============================================================
# 方案 1: 使用浏览器 Profile (推荐,最简单)
# ============================================================

async def crawl_twitter_with_profile(topic: str, max_tweets: int = 50):
    """
    使用持久化浏览器 Profile 爬取 Twitter 话题

    优点:
    - 保持登录状态
    - 无需手动处理 Cookie
    - 最接近真实用户行为

    使用方法:
    1. 首次运行时设置 headless=False
    2. 手动登录 Twitter
    3. 之后可以使用 headless=True 自动爬取

    参数:
    - topic: 话题关键词,如 "Python" 或 "#AI"
    - max_tweets: 最多爬取多少条推文
    """
    print(f"\n🐦 开始爬取 Twitter 话题: {topic}")
    print(f"📊 目标推文数: {max_tweets}")

    # 创建用户数据目录
    profile_dir = Path.home() / ".crawl4ai" / "twitter_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)

    # 配置浏览器使用持久化 Profile
    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=False,  # 首次运行设为 False,手动登录后可改为 True
        user_data_dir=str(profile_dir),
        use_persistent_context=True,
        verbose=True,
        viewport={"width": 1280, "height": 1024},
        # 反检测配置
        accept_downloads=False,
        java_script_enabled=True,
    )

    # Twitter 搜索 URL
    search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

    # 配置虚拟滚动以加载更多推文
    virtual_scroll_config = VirtualScrollConfig(
        container_selector='[data-testid="primaryColumn"]',  # Twitter 主时间线
        scroll_count=max_tweets // 10,  # 每次滚动约加载 10 条
        scroll_by="container_height",
        wait_after_scroll=2.0,  # 等待内容加载
    )

    # 定义提取模式 (Twitter 的 DOM 结构)
    extraction_schema = {
        "name": "Twitter Posts",
        "baseSelector": 'article[data-testid="tweet"]',
        "fields": [
            {
                "name": "author",
                "selector": '[data-testid="User-Name"] span',
                "type": "text",
            },
            {
                "name": "username",
                "selector": '[data-testid="User-Name"] a[role="link"]',
                "type": "attribute",
                "attribute": "href",
            },
            {
                "name": "tweet_text",
                "selector": '[data-testid="tweetText"]',
                "type": "text",
            },
            {
                "name": "timestamp",
                "selector": "time",
                "type": "attribute",
                "attribute": "datetime",
            },
            {
                "name": "likes",
                "selector": '[data-testid="like"] span',
                "type": "text",
            },
            {
                "name": "retweets",
                "selector": '[data-testid="retweet"] span',
                "type": "text",
            },
            {
                "name": "replies",
                "selector": '[data-testid="reply"] span',
                "type": "text",
            },
        ],
    }

    crawl_config = CrawlerRunConfig(
        virtual_scroll_config=virtual_scroll_config,
        extraction_strategy=JsonCssExtractionStrategy(extraction_schema),
        cache_mode=CacheMode.BYPASS,
        wait_until="networkidle",  # 等待网络空闲
        page_timeout=60000,  # 60 秒超时
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        print("\n🌐 正在访问 Twitter 搜索页面...")
        print(f"📍 URL: {search_url}")
        print("\n⚠️  如果这是首次运行:")
        print("   1. 浏览器会打开 Twitter")
        print("   2. 请手动登录您的 Twitter 账号")
        print("   3. 登录成功后,按 Ctrl+C 停止程序")
        print("   4. 下次运行时会自动使用已保存的登录状态\n")

        result = await crawler.arun(url=search_url, config=crawl_config)

        if not result.success:
            print(f"\n❌ 爬取失败: {result.error_message}")
            return None

        # 解析提取的推文
        try:
            tweets = json.loads(result.extracted_content)
            print(f"\n✅ 成功提取 {len(tweets)} 条推文!")

            # 保存结果
            output_file = f"twitter_{topic.replace(' ', '_')}_tweets.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(tweets, f, ensure_ascii=False, indent=2)

            print(f"💾 结果已保存至: {output_file}")

            # 显示前 3 条推文预览
            print("\n📝 推文预览:")
            for i, tweet in enumerate(tweets[:3], 1):
                print(f"\n--- 推文 {i} ---")
                print(f"👤 作者: {tweet.get('author', 'N/A')}")
                print(f"📝 内容: {tweet.get('tweet_text', 'N/A')[:100]}...")
                print(f"⏰ 时间: {tweet.get('timestamp', 'N/A')}")
                print(f"❤️  点赞: {tweet.get('likes', '0')}")

            return tweets

        except json.JSONDecodeError as e:
            print(f"\n⚠️  JSON 解析失败: {e}")
            print("💡 可能需要调整提取选择器或检查登录状态")
            return None


# ============================================================
# 方案 2: 使用 Cookies (适合程序化访问)
# ============================================================

async def crawl_twitter_with_cookies(topic: str, cookies_file: str):
    """
    使用保存的 Cookies 爬取 Twitter

    Cookies 获取方法:
    1. 使用浏览器扩展(如 EditThisCookie)导出 cookies.json
    2. 或使用开发者工具 > Application > Cookies 手动复制

    参数:
    - topic: 话题关键词
    - cookies_file: Cookies JSON 文件路径
    """
    print(f"\n🐦 使用 Cookies 爬取 Twitter 话题: {topic}")

    # 加载 Cookies
    if not os.path.exists(cookies_file):
        print(f"❌ Cookies 文件不存在: {cookies_file}")
        print("\n💡 获取 Cookies 的方法:")
        print("   1. 在浏览器登录 Twitter")
        print("   2. 使用 EditThisCookie 等扩展导出 cookies")
        print("   3. 保存为 JSON 格式")
        return

    with open(cookies_file, "r") as f:
        cookies = json.load(f)

    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=True,
        verbose=True,
    )

    # 创建自定义钩子来注入 Cookies
    async def inject_cookies(page, context, **kwargs):
        """在页面加载前注入 Cookies"""
        await context.add_cookies(cookies)
        print("✅ Cookies 已注入")

    search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

    async with AsyncWebCrawler(config=browser_config) as crawler:
        # 设置 before_goto 钩子
        crawler.crawler_strategy.set_hook("before_goto", inject_cookies)

        result = await crawler.arun(
            url=search_url,
            config=CrawlerRunConfig(
                cache_mode=CacheMode.BYPASS,
                wait_until="networkidle",
            ),
        )

        if result.success:
            print(f"✅ 页面内容长度: {len(result.html)} 字符")
            # 后续处理...
        else:
            print(f"❌ 爬取失败: {result.error_message}")


# ============================================================
# 方案 3: 深度爬取多个话题相关推文
# ============================================================

async def crawl_twitter_deep(topic: str):
    """
    深度爬取:先爬取话题页,再爬取相关用户的推文

    适合场景:
    - 需要大量数据
    - 需要追溯推文链接
    - 需要用户资料信息
    """
    from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
    from crawl4ai.deep_crawling.filters import URLPatternFilter, FilterChain

    print(f"\n🔍 深度爬取 Twitter 话题: {topic}")

    profile_dir = Path.home() / ".crawl4ai" / "twitter_profile"

    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=False,
        user_data_dir=str(profile_dir),
        use_persistent_context=True,
    )

    # 只爬取推文和用户页面
    url_filter = URLPatternFilter(
        patterns=[
            "*/status/*",  # 单条推文
            "*/search?q=*",  # 搜索结果
        ]
    )

    deep_crawl_strategy = BFSDeepCrawlStrategy(
        max_depth=2,
        max_pages=20,
        include_external=False,
        filter_chain=FilterChain([url_filter]),
    )

    crawl_config = CrawlerRunConfig(
        deep_crawl_strategy=deep_crawl_strategy,
        cache_mode=CacheMode.BYPASS,
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        search_url = f"https://twitter.com/search?q={topic}&src=typed_query"
        results = await crawler.arun(url=search_url, config=crawl_config)

        print(f"\n✅ 深度爬取完成,共 {len(results)} 个页面")
        for result in results:
            print(f"📄 {result.url}")


# ============================================================
# 辅助函数
# ============================================================

def analyze_tweets(tweets: list):
    """分析推文数据"""
    if not tweets:
        return

    print("\n📊 推文数据分析:")
    print(f"   总推文数: {len(tweets)}")

    # 统计点赞数
    likes = [int(t.get('likes', '0').replace(',', '').replace('K', '000').replace('M', '000000') or 0)
             for t in tweets]
    if likes:
        print(f"   平均点赞: {sum(likes) / len(likes):.1f}")
        print(f"   最高点赞: {max(likes)}")

    # 统计作者
    authors = [t.get('author') for t in tweets if t.get('author')]
    if authors:
        from collections import Counter
        top_authors = Counter(authors).most_common(5)
        print("\n   最活跃作者:")
        for author, count in top_authors:
            print(f"   - {author}: {count} 条推文")


# ============================================================
# 主程序
# ============================================================

async def main():
    """主程序入口"""

    # 选择您要爬取的话题
    topic = "Crawl4AI"  # 修改为您想要的话题

    print("="*60)
    print("🐦 Twitter/X 话题爬虫")
    print("="*60)

    # 方式 1: 使用浏览器 Profile (推荐)
    tweets = await crawl_twitter_with_profile(topic, max_tweets=30)

    if tweets:
        analyze_tweets(tweets)

    # 方式 2: 使用 Cookies (取消注释以使用)
    # await crawl_twitter_with_cookies(topic, "twitter_cookies.json")

    # 方式 3: 深度爬取 (取消注释以使用)
    # await crawl_twitter_deep(topic)

    print("\n✅ 爬取任务完成!")


if __name__ == "__main__":
    # 运行爬虫
    asyncio.run(main())
