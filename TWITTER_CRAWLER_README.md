# 🐦 使用 Crawl4AI 爬取 Twitter/X 话题帖子

## 📋 目录
- [快速开始](#快速开始)
- [详细配置](#详细配置)
- [常见问题](#常见问题)
- [高级用法](#高级用法)
- [法律与道德](#法律与道德)

---

## 🚀 快速开始

### 前置要求

1. **安装 Crawl4AI**
```bash
pip install crawl4ai
playwright install chromium
```

2. **Twitter 账号**
   - 需要一个有效的 Twitter/X 账号
   - 首次运行需要手动登录

### 30 秒上手

1. **运行快速入门脚本**
```bash
python twitter_quick_start.py
```

2. **首次运行流程**
   - 浏览器会自动打开 Twitter
   - **手动登录**您的 Twitter 账号
   - 登录成功后,程序自动继续
   - 推文数据会保存到 `tweets_<话题>.json`

3. **修改要爬取的话题**
```python
# 在 twitter_quick_start.py 中修改
TOPIC = "AI"  # 改为您想要的话题
```

---

## 📖 详细配置

### 方案 1: 浏览器 Profile (推荐)

**优点:**
- ✅ 最简单,无需处理 Cookies
- ✅ 保持登录状态,下次自动登录
- ✅ 最接近真实用户行为,不易被检测

**实现代码:**
```python
from pathlib import Path
from crawl4ai import AsyncWebCrawler, BrowserConfig

# 创建持久化 Profile 目录
profile_path = Path.home() / ".crawl4ai" / "twitter_profile"

browser_config = BrowserConfig(
    browser_type="chromium",
    headless=False,  # 首次必须是 False
    user_data_dir=str(profile_path),
    use_persistent_context=True,
)

async with AsyncWebCrawler(config=browser_config) as crawler:
    result = await crawler.arun(url="https://twitter.com/search?q=AI")
```

**首次运行后:**
```python
# 可以改为 headless=True 实现后台运行
browser_config = BrowserConfig(
    browser_type="chromium",
    headless=True,  # 现在可以后台运行了
    user_data_dir=str(profile_path),
    use_persistent_context=True,
)
```

### 方案 2: 使用 Cookies

**适用场景:**
- 需要在多台机器上运行
- 需要使用不同账号
- 自动化部署

**步骤 1: 导出 Cookies**

方法 A - 使用浏览器扩展:
1. 安装 [EditThisCookie](https://chrome.google.com/webstore/detail/editthiscookie/) 扩展
2. 登录 Twitter
3. 点击扩展图标 → Export → 复制 JSON

方法 B - 使用开发者工具:
1. 登录 Twitter
2. F12 打开开发者工具
3. Application → Cookies → twitter.com
4. 手动复制所有 Cookie

**步骤 2: 保存 Cookies**
```json
// twitter_cookies.json
[
  {
    "name": "auth_token",
    "value": "your_auth_token_here",
    "domain": ".twitter.com",
    "path": "/",
    "expires": 1234567890,
    "httpOnly": true,
    "secure": true
  },
  // ... 其他 cookies
]
```

**步骤 3: 使用 Cookies 爬取**
```python
import json
from crawl4ai import AsyncWebCrawler, BrowserConfig

# 加载 Cookies
with open("twitter_cookies.json", "r") as f:
    cookies = json.load(f)

async def inject_cookies(page, context, **kwargs):
    await context.add_cookies(cookies)

async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
    crawler.crawler_strategy.set_hook("before_goto", inject_cookies)
    result = await crawler.arun(url="https://twitter.com/search?q=AI")
```

### 虚拟滚动配置

Twitter 使用无限滚动加载推文,需要配置虚拟滚动:

```python
from crawl4ai import VirtualScrollConfig

scroll_config = VirtualScrollConfig(
    container_selector='[data-testid="primaryColumn"]',  # Twitter 主时间线容器
    scroll_count=10,         # 滚动次数 (每次约加载 10 条推文)
    scroll_by="container_height",  # 每次滚动一个容器高度
    wait_after_scroll=2.0    # 等待加载时间(秒)
)
```

**参数说明:**
- `scroll_count`: 滚动次数,根据需要调整
  - 10 次 ≈ 100 条推文
  - 20 次 ≈ 200 条推文
- `wait_after_scroll`: 每次滚动后等待时间
  - 网络慢: 2-3 秒
  - 网络快: 1-2 秒

### 数据提取配置

使用 CSS 选择器精确提取推文字段:

```python
from crawl4ai import JsonCssExtractionStrategy

extraction_schema = {
    "name": "Twitter Posts",
    "baseSelector": 'article[data-testid="tweet"]',  # 推文容器
    "fields": [
        {
            "name": "author",
            "selector": '[data-testid="User-Name"] span',
            "type": "text"
        },
        {
            "name": "username",
            "selector": '[data-testid="User-Name"] a[role="link"]',
            "type": "attribute",
            "attribute": "href"
        },
        {
            "name": "tweet_text",
            "selector": '[data-testid="tweetText"]',
            "type": "text"
        },
        {
            "name": "timestamp",
            "selector": "time",
            "type": "attribute",
            "attribute": "datetime"
        },
        {
            "name": "likes",
            "selector": '[data-testid="like"] span',
            "type": "text"
        },
        {
            "name": "retweets",
            "selector": '[data-testid="retweet"] span',
            "type": "text"
        },
        {
            "name": "replies",
            "selector": '[data-testid="reply"] span',
            "type": "text"
        },
        {
            "name": "tweet_url",
            "selector": 'a[href*="/status/"]',
            "type": "attribute",
            "attribute": "href"
        },
    ]
}

extraction_strategy = JsonCssExtractionStrategy(extraction_schema)
```

**提取的数据示例:**
```json
[
  {
    "author": "John Doe",
    "username": "/johndoe",
    "tweet_text": "Excited about the new AI developments!",
    "timestamp": "2025-11-18T10:30:00.000Z",
    "likes": "42",
    "retweets": "15",
    "replies": "8",
    "tweet_url": "/johndoe/status/1234567890"
  }
]
```

---

## 🔧 完整示例

### 示例 1: 爬取单个话题

```python
import asyncio
import json
from pathlib import Path
from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CrawlerRunConfig,
    VirtualScrollConfig,
    JsonCssExtractionStrategy,
    CacheMode
)

async def crawl_twitter_topic(topic: str):
    # 1. 配置浏览器
    profile_path = Path.home() / ".crawl4ai" / "twitter_profile"
    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=False,
        user_data_dir=str(profile_path),
        use_persistent_context=True,
    )

    # 2. 配置滚动
    scroll_config = VirtualScrollConfig(
        container_selector='[data-testid="primaryColumn"]',
        scroll_count=10,
        scroll_by="container_height",
        wait_after_scroll=2.0
    )

    # 3. 配置提取
    extraction_schema = {
        "name": "Tweets",
        "baseSelector": 'article[data-testid="tweet"]',
        "fields": [
            {"name": "author", "selector": '[data-testid="User-Name"] span', "type": "text"},
            {"name": "text", "selector": '[data-testid="tweetText"]', "type": "text"},
            {"name": "time", "selector": "time", "type": "attribute", "attribute": "datetime"},
        ]
    }

    crawl_config = CrawlerRunConfig(
        virtual_scroll_config=scroll_config,
        extraction_strategy=JsonCssExtractionStrategy(extraction_schema),
        cache_mode=CacheMode.BYPASS,
    )

    # 4. 执行爬取
    url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=crawl_config)

        if result.success:
            tweets = json.loads(result.extracted_content)
            print(f"✅ 提取了 {len(tweets)} 条推文")

            # 保存结果
            with open(f"tweets_{topic}.json", "w", encoding="utf-8") as f:
                json.dump(tweets, f, ensure_ascii=False, indent=2)

            return tweets

# 运行
asyncio.run(crawl_twitter_topic("Python"))
```

### 示例 2: 批量爬取多个话题

```python
async def crawl_multiple_topics(topics: list):
    """批量爬取多个话题"""
    all_results = {}

    for topic in topics:
        print(f"\n🔍 正在爬取话题: {topic}")
        tweets = await crawl_twitter_topic(topic)
        all_results[topic] = tweets

        # 避免请求过快
        await asyncio.sleep(5)

    return all_results

# 使用
topics = ["Python", "JavaScript", "AI", "MachineLearning"]
results = asyncio.run(crawl_multiple_topics(topics))
```

### 示例 3: 爬取用户时间线

```python
async def crawl_user_timeline(username: str):
    """爬取特定用户的推文"""
    url = f"https://twitter.com/{username}"

    # 配置与话题爬取类似
    # ...

    async with AsyncWebCrawler(config=browser_config) as crawler:
        result = await crawler.arun(url=url, config=crawl_config)
        return result
```

---

## ❓ 常见问题

### Q1: 为什么爬取失败或只能看到"登录"页面?

**原因:** Twitter 需要登录才能查看内容

**解决方案:**
1. 确保 `headless=False` (首次运行)
2. 手动登录 Twitter
3. 等待浏览器保存登录状态
4. 下次可以使用 `headless=True`

### Q2: 为什么只爬取到很少的推文?

**可能原因:**
1. `scroll_count` 设置太小
2. `wait_after_scroll` 时间不够
3. 网络速度慢

**解决方案:**
```python
scroll_config = VirtualScrollConfig(
    scroll_count=20,  # 增加滚动次数
    wait_after_scroll=3.0  # 增加等待时间
)
```

### Q3: 如何避免被 Twitter 检测/封禁?

**最佳实践:**

1. **使用真实的浏览器 Profile**
```python
user_data_dir=str(profile_path)  # 使用持久化 Profile
```

2. **添加随机延迟**
```python
import random
await asyncio.sleep(random.uniform(2, 5))
```

3. **限制爬取速度**
```python
# 不要一次爬取太多
scroll_count=10  # 而不是 100
```

4. **模拟真实用户行为**
```python
crawl_config = CrawlerRunConfig(
    simulate_user=True,  # 模拟鼠标移动等
    magic=True,  # 启用反检测
)
```

5. **使用代理**
```python
browser_config = BrowserConfig(
    proxy={"server": "http://proxy.example.com:8080"}
)
```

### Q4: CSS 选择器失效怎么办?

Twitter 的 DOM 结构可能会变化。

**调试方法:**
1. 设置 `headless=False` 查看实际页面
2. 使用浏览器开发者工具检查元素
3. 更新选择器

**常用选择器:**
```python
# 推文容器
'article[data-testid="tweet"]'

# 用户名
'[data-testid="User-Name"]'

# 推文文本
'[data-testid="tweetText"]'

# 时间戳
'time[datetime]'

# 互动数据
'[data-testid="like"]'
'[data-testid="retweet"]'
'[data-testid="reply"]'
```

### Q5: 如何处理验证码?

如果 Twitter 要求验证:

1. **首选方案:** 使用持久化 Profile,验证后状态会保存
2. **备用方案:** 使用已验证的 Cookies
3. **避免触发:** 减慢爬取速度,使用代理

### Q6: 能否使用 LLM 提取更智能的信息?

可以! 使用 `LLMExtractionStrategy`:

```python
from crawl4ai import LLMExtractionStrategy, LLMConfig
from pydantic import BaseModel, Field

class Tweet(BaseModel):
    author: str = Field(description="推文作者")
    content: str = Field(description="推文内容")
    sentiment: str = Field(description="情感倾向: 正面/负面/中性")
    topics: list[str] = Field(description="推文涉及的话题")

extraction_strategy = LLMExtractionStrategy(
    llm_config=LLMConfig(
        provider="openai/gpt-4o-mini",
        api_token="your-api-key"
    ),
    schema=Tweet.model_json_schema(),
    instruction="从推文中提取信息,并分析情感倾向和话题标签"
)
```

---

## 🚀 高级用法

### 实时监控话题

持续监控话题的新推文:

```python
async def monitor_topic(topic: str, interval: int = 60):
    """每隔一段时间爬取新推文"""
    seen_tweets = set()

    while True:
        print(f"\n🔄 检查话题 '{topic}' 的新推文...")
        tweets = await crawl_twitter_topic(topic)

        # 过滤出新推文
        new_tweets = []
        for tweet in tweets:
            tweet_id = tweet.get("tweet_url", "")
            if tweet_id not in seen_tweets:
                seen_tweets.add(tweet_id)
                new_tweets.append(tweet)

        if new_tweets:
            print(f"📬 发现 {len(new_tweets)} 条新推文")
            # 处理新推文...

        # 等待下一次检查
        await asyncio.sleep(interval)

# 每 60 秒检查一次
asyncio.run(monitor_topic("AI", interval=60))
```

### 深度爬取 - 追踪链接

爬取推文中的链接内容:

```python
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy

async def crawl_with_links(topic: str):
    """爬取推文及其包含的链接"""
    deep_strategy = BFSDeepCrawlStrategy(
        max_depth=2,  # 爬取推文 + 链接内容
        max_pages=50,
    )

    config = CrawlerRunConfig(
        deep_crawl_strategy=deep_strategy,
        # ... 其他配置
    )

    async with AsyncWebCrawler() as crawler:
        results = await crawler.arun(url=search_url, config=config)
```

### 数据分析

分析爬取的推文:

```python
import pandas as pd
from collections import Counter

def analyze_tweets(tweets: list):
    """分析推文数据"""
    df = pd.DataFrame(tweets)

    # 1. 统计信息
    print(f"总推文数: {len(df)}")
    print(f"独立作者: {df['author'].nunique()}")

    # 2. 最活跃用户
    top_authors = df['author'].value_counts().head(10)
    print("\n最活跃用户:")
    print(top_authors)

    # 3. 时间分布
    df['time'] = pd.to_datetime(df['time'])
    df['hour'] = df['time'].dt.hour
    hourly_dist = df['hour'].value_counts().sort_index()
    print("\n按小时分布:")
    print(hourly_dist)

    # 4. 热门词汇
    all_text = " ".join(df['text'].astype(str))
    words = all_text.lower().split()
    word_freq = Counter(words).most_common(20)
    print("\n热门词汇:")
    for word, count in word_freq:
        print(f"  {word}: {count}")

    return df
```

---

## ⚖️ 法律与道德

### ⚠️ 重要提醒

1. **遵守服务条款**
   - Twitter 服务条款: https://twitter.com/tos
   - 不得用于商业用途(除非有授权)
   - 不得大规模爬取

2. **尊重隐私**
   - 不爬取私人账号
   - 不泄露用户隐私信息
   - 遵守 GDPR 等隐私法规

3. **合理使用**
   - 限制爬取频率
   - 不要给服务器造成负担
   - 考虑使用 Twitter API (官方渠道)

4. **数据使用**
   - 仅用于研究/学习目的
   - 不用于骚扰或垃圾信息
   - 注明数据来源

### Twitter API 替代方案

如果需要大规模数据,建议使用官方 API:

- **Twitter API v2**: https://developer.twitter.com/en/docs/twitter-api
- **学术研究访问**: https://developer.twitter.com/en/products/twitter-api/academic-research

**API 的优势:**
- ✅ 合法合规
- ✅ 稳定可靠
- ✅ 结构化数据
- ✅ 更高的速率限制(付费)

---

## 📚 相关资源

- **Crawl4AI 官方文档**: https://docs.crawl4ai.com
- **Crawl4AI GitHub**: https://github.com/unclecode/crawl4ai
- **Twitter API 文档**: https://developer.twitter.com/en/docs

---

## 🤝 贡献

欢迎改进本指南!

- 报告问题: https://github.com/unclecode/crawl4ai/issues
- 提交改进: 发送 Pull Request

---

**免责声明:** 本指南仅供教育和研究目的。使用者需自行承担使用责任,确保遵守相关法律法规和平台服务条款。
