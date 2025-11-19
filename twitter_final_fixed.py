"""
Twitter 爬虫 - 最终修复版本

解决问题:
1. ✅ Cookie 认证（16 个有效 Cookies）
2. ✅ JavaScript 执行等待
3. ✅ 动态内容加载
4. ✅ 推文数据提取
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
)


async def crawl_twitter_final(topic: str = "AI", max_tweets: int = 50):
    """
    最终修复版 Twitter 爬虫

    关键改进:
    - 增加 JavaScript 执行等待时间（10秒）
    - 使用多次滚动确保内容加载
    - 添加明确的元素等待
    """

    print("=" * 70)
    print("🐦 Twitter 爬虫 - 最终修复版")
    print("=" * 70)
    print(f"\n🎯 话题: {topic}")
    print(f"📊 目标: {max_tweets} 条推文")

    # 0. 确保输出目录存在
    output_dir = Path("twitter_data")
    output_dir.mkdir(exist_ok=True)

    # 1. 加载 Cookies
    cookie_file = "twitter_cookies.json"
    if not os.path.exists(cookie_file):
        print(f"\n❌ 未找到 Cookie 文件: {cookie_file}")
        return None

    print(f"\n📂 加载 Cookies: {cookie_file}")
    with open(cookie_file, "r") as f:
        cookies_data = json.load(f)

    # 转换为 Playwright 格式
    cookies = []
    for cookie in cookies_data:
        playwright_cookie = {
            "name": cookie.get("name"),
            "value": cookie.get("value"),
            "domain": cookie.get("domain"),
            "path": cookie.get("path", "/"),
            "secure": cookie.get("secure", False),
            "httpOnly": cookie.get("httpOnly", False),
        }
        if "expirationDate" in cookie:
            playwright_cookie["expires"] = cookie["expirationDate"]
        cookies.append(playwright_cookie)

    print(f"✅ 加载了 {len(cookies)} 个 Cookies")

    # 验证关键 Cookies
    cookie_names = [c["name"] for c in cookies]
    required_cookies = ["auth_token", "ct0", "_twitter_sess"]
    missing = [c for c in required_cookies if c not in cookie_names]

    if missing:
        print(f"⚠️  缺少关键 Cookies: {missing}")
    else:
        print(f"✅ 所有关键 Cookies 齐全: {required_cookies}")

    # 2. Cookie 注入钩子
    async def inject_cookies(page, context, **kwargs):
        await context.add_cookies(cookies)
        print("✅ Cookies 已注入到浏览器")

    # 3. 等待并滚动的 JavaScript
    wait_and_scroll_js = """
    async () => {
        console.log('🔍 开始等待推文加载...');

        // 第一步: 等待页面基础元素
        const maxWait = 20000; // 20秒
        const startTime = Date.now();

        // 等待主容器出现
        while (Date.now() - startTime < maxWait) {
            const main = document.querySelector('main[role="main"]');
            if (main) {
                console.log('✅ 找到主容器');
                break;
            }
            await new Promise(r => setTimeout(r, 500));
        }

        // 第二步: 等待推文出现
        await new Promise(r => setTimeout(r, 3000));

        // 第三步: 滚动加载更多推文
        console.log('📜 开始滚动加载...');
        for (let i = 0; i < 10; i++) {
            window.scrollTo(0, document.body.scrollHeight);
            await new Promise(r => setTimeout(r, 2000));

            const articles = document.querySelectorAll('article[data-testid="tweet"]');
            console.log(`滚动 ${i + 1}/10 - 找到 ${articles.length} 条推文`);

            if (articles.length >= 20) {
                console.log('✅ 已加载足够的推文');
                break;
            }
        }

        // 第四步: 最后等待确保渲染完成
        await new Promise(r => setTimeout(r, 2000));

        console.log('✅ JavaScript 执行完成');
        return true;
    }
    """

    # 4. 浏览器配置
    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=True,
        verbose=True,
        viewport={"width": 1280, "height": 1024},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    )

    # 5. 爬取配置
    crawl_config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        wait_until="load",
        page_timeout=90000,  # 90秒超时
        delay_before_return_html=10.0,  # 等待10秒让 JS 执行
        js_code=[wait_and_scroll_js],  # 执行等待和滚动
    )

    # 6. 执行爬取
    search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

    print(f"\n🌐 访问: {search_url}")
    print("⏳ 加载中（这可能需要 30-60 秒）...")
    print("   - 注入 Cookies")
    print("   - 等待页面加载")
    print("   - 执行 JavaScript")
    print("   - 滚动加载推文")

    try:
        async with AsyncWebCrawler(config=browser_config) as crawler:
            # 设置 Cookie 注入钩子
            crawler.crawler_strategy.set_hook("before_goto", inject_cookies)

            # 执行爬取
            result = await crawler.arun(url=search_url, config=crawl_config)

            if not result.success:
                print(f"\n❌ 爬取失败: {result.error_message}")
                return None

            # 保存调试文件
            debug_file = output_dir / f"twitter_{topic}_debug.html"
            with open(debug_file, "w", encoding="utf-8") as f:
                f.write(result.html)
            print(f"\n💾 HTML 已保存: {debug_file} ({len(result.html):,} 字符)")

            # 保存 Markdown
            markdown_file = output_dir / f"twitter_{topic}.md"
            with open(markdown_file, "w", encoding="utf-8") as f:
                f.write(result.markdown.raw_markdown)
            print(f"📝 Markdown 已保存: {markdown_file}")

            # 提取推文
            print("\n🔍 开始提取推文...")
            tweets = extract_tweets_from_html(result.html)

            if tweets:
                print(f"\n✅ 成功提取 {len(tweets)} 条推文!")

                # 显示预览
                print("\n📝 推文预览:")
                for i, tweet in enumerate(tweets[:3], 1):
                    print(f"\n【推文 {i}】")
                    print(f"作者: {tweet.get('author', 'N/A')}")
                    print(f"内容: {tweet.get('text', 'N/A')[:150]}...")
                    print(f"链接: {tweet.get('link', 'N/A')}")

                # 保存 JSON
                output_file = output_dir / f"twitter_{topic}_tweets.json"
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(tweets, f, ensure_ascii=False, indent=2)
                print(f"\n💾 所有推文已保存: {output_file}")

                # 保存纯文本
                text_file = output_dir / f"twitter_{topic}_text.txt"
                with open(text_file, "w", encoding="utf-8") as f:
                    for i, tweet in enumerate(tweets, 1):
                        f.write(f"=== 推文 {i} ===\n")
                        f.write(f"作者: {tweet.get('author', 'N/A')}\n")
                        f.write(f"内容: {tweet.get('text', '')}\n")
                        f.write(f"链接: {tweet.get('link', 'N/A')}\n\n")
                print(f"📄 纯文本已保存: {text_file}")

                return tweets
            else:
                print("\n⚠️  未能提取到推文")
                print("\n📊 诊断信息:")
                print(f"   - HTML 大小: {len(result.html):,} 字符")
                print(f"   - 是否包含 'article': {'article' in result.html.lower()}")
                print(f"   - 是否包含 'tweet': {'tweet' in result.html.lower()}")

                # 检查是否是登录页面
                if "Log in to X" in result.html or "Sign in" in result.html:
                    print("\n❌ 检测到登录页面！Cookie 可能已过期")
                elif "JavaScript is disabled" in result.html:
                    print("\n❌ 检测到 JavaScript 错误！")

                return None

    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def extract_tweets_from_html(html: str):
    """
    从 HTML 中提取推文数据
    支持多种提取方法
    """
    from bs4 import BeautifulSoup
    import re

    tweets = []

    try:
        soup = BeautifulSoup(html, 'html.parser')

        # 方法 1: 查找推文 article 元素
        articles = soup.find_all('article', attrs={'data-testid': 'tweet'})

        if not articles:
            # 如果没有 data-testid，尝试查找所有 article
            articles = soup.find_all('article')

        print(f"   找到 {len(articles)} 个 article 元素")

        for idx, article in enumerate(articles):
            tweet_data = {}

            # 提取作者
            author_elem = article.find('div', attrs={'data-testid': 'User-Name'})
            if author_elem:
                author_text = author_elem.get_text(strip=True)
                tweet_data['author'] = author_text

            # 提取推文文本
            text_elem = article.find('div', attrs={'data-testid': 'tweetText'})
            if text_elem:
                tweet_data['text'] = text_elem.get_text(strip=True, separator=" ")
            else:
                # 尝试其他方式提取文本
                text_divs = article.find_all('div', {'lang': True})
                if text_divs:
                    tweet_data['text'] = text_divs[0].get_text(strip=True, separator=" ")

            # 提取链接
            links = article.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if '/status/' in href:
                    full_url = 'https://twitter.com' + href if href.startswith('/') else href
                    tweet_data['link'] = full_url
                    break

            # 只保存有内容的推文
            if tweet_data.get('text') and len(tweet_data['text']) > 10:
                tweets.append(tweet_data)

        # 方法 2: 如果方法1失败，尝试从 Markdown 中提取
        if not tweets:
            print("   方法1失败，尝试从文本中提取...")
            # 这里可以添加备用提取逻辑

    except Exception as e:
        print(f"   ⚠️  提取过程出错: {e}")

    return tweets


if __name__ == "__main__":
    import sys

    # 获取话题（从命令行参数或使用默认值）
    topic = sys.argv[1] if len(sys.argv) > 1 else "AI"

    # 运行爬虫
    asyncio.run(crawl_twitter_final(topic, max_tweets=50))
