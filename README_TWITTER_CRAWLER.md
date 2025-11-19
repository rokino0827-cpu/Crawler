# Twitter 推文爬虫 🐦

基于 Crawl4AI 的 Twitter 推文爬取工具，支持按话题搜索并提取结构化推文数据。

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Crawl4AI](https://img.shields.io/badge/Crawl4AI-0.7.7-green.svg)](https://github.com/unclecode/crawl4ai)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Stable-brightgreen.svg)]()

---

## ✨ 特性

- 🔐 **Cookie 认证** - 支持登录状态爬取
- ⚡ **高效爬取** - 异步处理，20 秒完成
- 📊 **多格式输出** - JSON、TXT、Markdown、HTML
- 🎯 **精准提取** - 作者、内容、链接完整提取
- 📁 **自动管理** - 数据自动保存到指定文件夹
- 🔄 **智能滚动** - 自动加载更多推文
- 🛡️ **稳定可靠** - 完善的错误处理机制

---

## 📋 目录

- [快速开始](#快速开始)
- [安装](#安装)
- [使用方法](#使用方法)
- [输出格式](#输出格式)
- [配置说明](#配置说明)
- [数据处理示例](#数据处理示例)
- [常见问题](#常见问题)
- [进阶使用](#进阶使用)
- [故障排除](#故障排除)
- [贡献指南](#贡献指南)
- [许可证](#许可证)

---

## 🚀 快速开始

### 1. 克隆项目

```bash
cd /home/millenn/crawl4ai
```

### 2. 准备 Cookie

从浏览器导出 Twitter Cookies 并保存为 `twitter_cookies.json`。

> 📖 详细步骤见 [HOW_TO_GET_COOKIES.txt](./HOW_TO_GET_COOKIES.txt)

### 3. 运行爬虫

```bash
python3 twitter_final_fixed.py "AI"
```

### 4. 查看结果

```bash
# 查看 JSON 数据
cat twitter_data/twitter_AI_tweets.json | python3 -m json.tool

# 查看纯文本
cat twitter_data/twitter_AI_text.txt
```

**就这么简单！** 🎉

---

## 📦 安装

### 系统要求

- **操作系统**: Linux (推荐 Ubuntu/WSL)
- **Python**: 3.10 或更高版本
- **内存**: 至少 2GB
- **磁盘空间**: 500MB+

### 安装依赖

```bash
# 1. 安装 Crawl4AI
pip install -U crawl4ai

# 2. 安装浏览器驱动
crawl4ai-setup

# 3. 验证安装
crawl4ai-doctor
```

### WSL 用户额外步骤

```bash
# 安装系统依赖
sudo apt-get update
sudo apt-get install -y python3-pip

# 安装 Playwright 依赖
sudo playwright install-deps chromium
```

> 💡 详细配置见 [WSL_SETUP_GUIDE.md](./WSL_SETUP_GUIDE.md)

---

## 📖 使用方法

### 基础用法

```bash
python3 twitter_final_fixed.py "<话题>"
```

**示例**：

```bash
# 爬取 AI 话题
python3 twitter_final_fixed.py "AI"

# 爬取 Python 话题
python3 twitter_final_fixed.py "Python"

# 爬取中文话题
python3 twitter_final_fixed.py "人工智能"

# 爬取多词话题（带引号）
python3 twitter_final_fixed.py "Machine Learning"
```

### 自定义搜索

编辑 `twitter_final_fixed.py` 第 151 行：

```python
# 原始搜索（最新推文）
search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=live"

# 热门推文
search_url = f"https://twitter.com/search?q={topic}&src=typed_query&f=top"

# 特定用户
search_url = f"https://twitter.com/search?q=from:elonmusk&src=typed_query"

# 带标签
search_url = f"https://twitter.com/search?q=%23AI&src=typed_query"
```

---

## 📊 输出格式

每个话题生成 **4 个文件**，全部保存在 `twitter_data/` 文件夹：

### 1. JSON 格式 (`twitter_<话题>_tweets.json`)

结构化数据，适合程序处理：

```json
[
  {
    "author": "Grok@grok",
    "text": "Sundar Pichai's \"Geminiii\" tweet teases Google's launch of Gemini 3.0...",
    "link": "https://twitter.com/grok/status/1991006164390457498"
  }
]
```

**用途**：
- Python 数据分析
- 导入数据库
- pandas DataFrame
- 机器学习训练

### 2. 纯文本格式 (`twitter_<话题>_text.txt`)

人类可读格式：

```
=== 推文 1 ===
作者: Grok@grok
内容: Sundar Pichai's "Geminiii" tweet teases...
链接: https://twitter.com/grok/status/1991006164390457498

=== 推文 2 ===
...
```

**用途**：
- 直接阅读
- 文本编辑器查看
- 复制粘贴

### 3. Markdown 格式 (`twitter_<话题>.md`)

Crawl4AI 生成的原始 Markdown：

**用途**：
- 集成到文档
- Obsidian/Notion 笔记
- 静态网站生成

### 4. HTML 调试文件 (`twitter_<话题>_debug.html`)

完整页面 HTML（包含 JavaScript 渲染后的内容）：

**用途**：
- 调试提取失败
- 验证数据完整性
- 检查页面结构变化

---

## ⚙️ 配置说明

### Cookie 配置

**位置**: `twitter_cookies.json`

**必需 Cookies**:
- `auth_token` - 认证令牌
- `ct0` - CSRF 令牌
- `_twitter_sess` - 会话 Cookie（最关键！）

**数量**: 15-20 个 Cookies（完整导出）

**更新频率**: 每 2-4 周

> 📖 获取方法见 [HOW_TO_GET_COOKIES.txt](./HOW_TO_GET_COOKIES.txt)

### 爬取配置

编辑 `twitter_final_fixed.py`：

```python
# 第 131-138 行：浏览器配置
browser_config = BrowserConfig(
    browser_type="chromium",  # 或 "firefox", "webkit"
    headless=True,            # WSL 必须为 True
    verbose=True,             # 显示详细日志
    viewport={"width": 1280, "height": 1024},
)

# 第 141-147 行：爬取配置
crawl_config = CrawlerRunConfig(
    cache_mode=CacheMode.BYPASS,      # 绕过缓存
    wait_until="load",                # 等待策略
    page_timeout=90000,               # 超时时间（毫秒）
    delay_before_return_html=10.0,    # JS 执行等待（秒）
    js_code=[wait_and_scroll_js],     # JavaScript 代码
)
```

### 滚动配置

调整推文加载数量（第 76 行）：

```python
for (let i = 0; i < 10; i++) {  # 滚动次数
    window.scrollTo(0, document.body.scrollHeight);
    await new Promise(r => setTimeout(r, 2000));  # 每次滚动等待时间
}
```

**预期推文数**：
- 10 次滚动 → 10-20 条推文
- 20 次滚动 → 20-40 条推文
- 50 次滚动 → 50-100 条推文

---

## 💻 数据处理示例

### Python 基础操作

```python
import json

# 读取推文数据
with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 基础统计
print(f"总共 {len(tweets)} 条推文")
print(f"平均长度: {sum(len(t['text']) for t in tweets) // len(tweets)} 字符")

# 遍历推文
for tweet in tweets:
    print(f"{tweet['author']}: {tweet['text'][:50]}...")
```

### 导出为 CSV

```python
import json
import csv

# 读取 JSON
with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 导出 CSV
with open('tweets.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['author', 'text', 'link'])
    writer.writeheader()
    writer.writerows(tweets)

print("✅ 已导出为 CSV: tweets.csv")
```

### 关键词过滤

```python
import json

with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 过滤包含关键词的推文
keyword = "ChatGPT"
filtered = [t for t in tweets if keyword.lower() in t['text'].lower()]

print(f"包含 '{keyword}' 的推文: {len(filtered)} 条")

# 保存过滤结果
with open(f'tweets_filtered_{keyword}.json', 'w', encoding='utf-8') as f:
    json.dump(filtered, f, ensure_ascii=False, indent=2)
```

### 使用 pandas 分析

```python
import json
import pandas as pd

# 读取数据
with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 转换为 DataFrame
df = pd.DataFrame(tweets)

# 基础分析
print(df.describe())
print(df['author'].value_counts())

# 添加推文长度列
df['text_length'] = df['text'].str.len()

# 统计分析
print(f"平均长度: {df['text_length'].mean():.0f} 字符")
print(f"最长推文: {df['text_length'].max()} 字符")
print(f"最短推文: {df['text_length'].min()} 字符")

# 导出为 Excel
df.to_excel('tweets_analysis.xlsx', index=False)
```

### 词频统计

```python
import json
from collections import Counter
import re

with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 提取所有单词
all_words = []
for tweet in tweets:
    words = re.findall(r'\b[a-zA-Z]{3,}\b', tweet['text'].lower())
    all_words.extend(words)

# 统计词频
word_counts = Counter(all_words)

# 显示前 10 个高频词
print("Top 10 高频词:")
for word, count in word_counts.most_common(10):
    print(f"  {word}: {count} 次")
```

---

## ❓ 常见问题

### Q1: 为什么提取到 0 条推文？

**可能原因**：
1. Cookie 过期
2. 网络问题
3. JavaScript 未执行完成

**解决方法**：
```bash
# 1. 检查 HTML 文件
cat twitter_data/twitter_*_debug.html | grep -i "log in\|javascript"

# 2. 如果看到 "Log in to X" → 重新导出 Cookie
# 3. 如果看到 "JavaScript is disabled" → 增加等待时间
```

### Q2: Cookie 多久过期？

**答案**: 通常 2-4 周

**更新方法**：
1. 在 Windows 浏览器重新登录 Twitter
2. 使用 EditThisCookie 扩展导出
3. 替换 `twitter_cookies.json`

### Q3: 如何爬取更多推文？

**方法 1 - 增加滚动次数**：

编辑 `twitter_final_fixed.py` 第 76 行：
```javascript
for (let i = 0; i < 50; i++) {  // 改为 50 或更多
```

**方法 2 - 多次爬取合并**：
```bash
python3 twitter_final_fixed.py "AI"
# 等待 5 分钟
python3 twitter_final_fixed.py "AI"  # 再次爬取获取新推文
```

### Q4: 能否爬取特定用户的推文？

**可以！** 修改搜索 URL：

```python
# 爬取特定用户
search_url = f"https://twitter.com/elonmusk"

# 或搜索用户推文
search_url = f"https://twitter.com/search?q=from:elonmusk&src=typed_query"
```

### Q5: 网络超时怎么办？

**增加超时时间**：

编辑 `twitter_final_fixed.py` 第 145 行：
```python
crawl_config = CrawlerRunConfig(
    page_timeout=180000,  # 改为 3 分钟
    delay_before_return_html=15.0,  # 改为 15 秒
)
```

### Q6: 如何定时自动爬取？

**Linux/WSL (使用 cron)**：
```bash
# 编辑 crontab
crontab -e

# 添加定时任务（每小时爬取一次）
0 * * * * cd /home/millenn/crawl4ai && python3 twitter_final_fixed.py "AI" >> logs/crawl.log 2>&1
```

### Q7: 数据如何备份？

**方法 1 - 手动备份**：
```bash
cp -r twitter_data/ backup_$(date +%Y%m%d)/
```

**方法 2 - Git 版本控制**：
```bash
git add twitter_data/
git commit -m "Backup tweets data"
```

---

## 🔧 进阶使用

### 批量爬取多个话题

```bash
#!/bin/bash
# batch_crawl.sh

topics=("AI" "Python" "ChatGPT" "Machine Learning" "JavaScript")

for topic in "${topics[@]}"; do
    echo "正在爬取话题: $topic"
    python3 twitter_final_fixed.py "$topic"
    echo "✅ $topic 完成"
    echo "等待 60 秒..."
    sleep 60
done

echo "🎉 所有话题爬取完成！"
```

运行：
```bash
chmod +x batch_crawl.sh
./batch_crawl.sh
```

### 提取额外字段

编辑 `twitter_final_fixed.py` 的 `extract_tweets_from_html()` 函数：

```python
def extract_tweets_from_html(html: str):
    # ... 现有代码 ...

    for article in articles:
        tweet_data = {}

        # 现有字段
        # ... author, text, link ...

        # 新增：时间戳
        time_elem = article.find('time')
        if time_elem:
            tweet_data['timestamp'] = time_elem.get('datetime')

        # 新增：点赞数
        like_elem = article.find('div', attrs={'data-testid': 'like'})
        if like_elem:
            tweet_data['likes'] = like_elem.get_text(strip=True)

        # 新增：转发数
        retweet_elem = article.find('div', attrs={'data-testid': 'retweet'})
        if retweet_elem:
            tweet_data['retweets'] = retweet_elem.get_text(strip=True)

        tweets.append(tweet_data)
```

### 数据合并与去重

```python
import json
import glob

# 读取所有 JSON 文件
all_tweets = []
seen_links = set()

for file in glob.glob('twitter_data/twitter_*_tweets.json'):
    with open(file, 'r', encoding='utf-8') as f:
        tweets = json.load(f)

        # 添加话题标签
        topic = file.split('_')[1].replace('.json', '')

        for tweet in tweets:
            # 去重（基于链接）
            if tweet['link'] not in seen_links:
                tweet['topic'] = topic
                all_tweets.append(tweet)
                seen_links.add(tweet['link'])

# 保存合并结果
with open('all_tweets_merged.json', 'w', encoding='utf-8') as f:
    json.dump(all_tweets, f, ensure_ascii=False, indent=2)

print(f"✅ 合并完成: {len(all_tweets)} 条推文（已去重）")
```

### 情感分析

```python
import json
from textblob import TextBlob

# 安装依赖：pip install textblob

with open('twitter_data/twitter_AI_tweets.json', 'r', encoding='utf-8') as f:
    tweets = json.load(f)

# 分析情感
for tweet in tweets:
    analysis = TextBlob(tweet['text'])
    sentiment = analysis.sentiment.polarity

    # 分类
    if sentiment > 0.1:
        tweet['sentiment'] = 'positive'
    elif sentiment < -0.1:
        tweet['sentiment'] = 'negative'
    else:
        tweet['sentiment'] = 'neutral'

    tweet['sentiment_score'] = sentiment

# 统计
positive = sum(1 for t in tweets if t['sentiment'] == 'positive')
negative = sum(1 for t in tweets if t['sentiment'] == 'negative')
neutral = sum(1 for t in tweets if t['sentiment'] == 'neutral')

print(f"正面: {positive}, 负面: {negative}, 中性: {neutral}")

# 保存结果
with open('tweets_with_sentiment.json', 'w', encoding='utf-8') as f:
    json.dump(tweets, f, ensure_ascii=False, indent=2)
```

---

## 🛠️ 故障排除

### 问题 1: `ModuleNotFoundError: No module named 'crawl4ai'`

**解决**：
```bash
pip install -U crawl4ai
```

### 问题 2: `playwright._impl._errors.Error: Executable doesn't exist`

**解决**：
```bash
playwright install chromium
sudo playwright install-deps chromium
```

### 问题 3: `Page.goto: Timeout 90000ms exceeded`

**解决**：
```python
# 增加超时时间（第 145 行）
page_timeout=180000,  # 改为 3 分钟
```

### 问题 4: Cookie 认证失败

**症状**: HTML 显示 "Log in to X / X"

**解决**：
1. 确保从 **已登录** 的浏览器导出 Cookie
2. 使用 EditThisCookie 扩展（不要手动输入）
3. 确保包含 `auth_token`、`ct0`、`_twitter_sess`
4. Cookie 数量应该 15-20 个

### 问题 5: 提取到 0 条推文但 HTML 很大

**原因**: JavaScript 未执行完成

**解决**：
```python
# 增加等待时间（第 146 行）
delay_before_return_html=15.0,  # 改为 15 秒
```

### 调试技巧

```bash
# 1. 查看 HTML 内容
cat twitter_data/twitter_*_debug.html | head -100

# 2. 搜索关键字
grep -i "article\|tweet\|log in" twitter_data/twitter_*_debug.html

# 3. 检查 Cookie
cat twitter_cookies.json | python3 -m json.tool | grep -E "name|value" | head -20

# 4. 验证 Cookie 数量
cat twitter_cookies.json | grep '"name":' | wc -l
```

---

## 📂 项目结构

```
crawl4ai/
├── twitter_final_fixed.py       # 主爬虫脚本
├── extract_from_html.py         # HTML 提取工具
├── twitter_cookies.json         # Cookie 文件
│
├── twitter_data/                # 数据文件夹
│   ├── README.md
│   ├── twitter_AI_tweets.json
│   ├── twitter_AI_text.txt
│   ├── twitter_AI.md
│   ├── twitter_AI_debug.html
│   └── ...
│
├── old_files/                   # 旧文件
│   └── ...
│
└── docs/                        # 文档
    ├── README_TWITTER_CRAWLER.md  # 本文档
    ├── QUICK_START.md
    ├── TWITTER_USAGE_GUIDE.md
    ├── HOW_TO_GET_COOKIES.txt
    └── ...
```

---

## 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 贡献方向

- 🐛 修复 Bug
- ✨ 新增功能（如提取点赞数、转发数）
- 📝 改进文档
- 🧪 添加测试
- 🌐 多语言支持

---

## 📝 更新日志

### v1.0.0 (2025-11-19)

**新增**：
- ✅ 基于 Crawl4AI 的爬虫实现
- ✅ Cookie 认证支持
- ✅ 智能 JavaScript 执行和滚动
- ✅ 4 种输出格式（JSON、TXT、MD、HTML）
- ✅ 自动文件管理
- ✅ 完整文档系统

**已知问题**：
- Twitter API 可能随时变化，需要更新提取逻辑
- Cookie 有效期约 2-4 周
- 每次爬取推文数量有限（10-20 条）

---

## 📄 许可证

本项目采用 [Apache License 2.0](LICENSE) 许可证。

---

## 🙏 致谢

- [Crawl4AI](https://github.com/unclecode/crawl4ai) - 优秀的异步爬虫框架
- [Playwright](https://playwright.dev/) - 强大的浏览器自动化工具
- 所有贡献者和用户

---

## 📞 支持

遇到问题？

- 📖 查看 [完整文档](./TWITTER_USAGE_GUIDE.md)
- 🐛 提交 [Issue](https://github.com/unclecode/crawl4ai/issues)
- 💬 加入 [Discord 社区](https://discord.gg/jP8KfhDhyN)

---

## ⚠️ 免责声明

本工具仅供学习和研究使用。使用本工具时请遵守：

1. **Twitter 服务条款**：不要进行大规模爬取或滥用
2. **隐私保护**：尊重他人隐私，不要滥用数据
3. **法律法规**：遵守当地法律法规
4. **频率限制**：合理控制爬取频率，避免被封禁

**使用本工具造成的任何后果，由使用者自行承担。**

---

## 🌟 Star 历史

如果这个项目对您有帮助，请给一个 ⭐！

---

**最后更新**: 2025-11-19
**版本**: v1.0.0
**状态**: ✅ 稳定可用

---

<div align="center">

**Made with ❤️ using [Crawl4AI](https://github.com/unclecode/crawl4ai)**

[🏠 返回主页](../README.md) | [📖 完整文档](./TWITTER_USAGE_GUIDE.md) | [🚀 快速开始](./QUICK_START.md)

</div>
