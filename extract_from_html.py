"""
从 HTML 文件中提取 Twitter 内容的工具

使用方法:
    python3 extract_from_html.py debug_twitter_AI.html
"""

import sys
import json
from bs4 import BeautifulSoup
import re


def extract_tweets_from_html_file(html_file):
    """从 HTML 文件中提取推文"""

    print(f"\n📂 读取文件: {html_file}")

    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()

    print(f"📏 HTML 大小: {len(html):,} 字符")

    soup = BeautifulSoup(html, 'html.parser')

    # 提取方法 1: 查找 article 元素
    print("\n🔍 方法 1: 查找 article 元素...")
    articles = soup.find_all('article')
    print(f"   找到 {len(articles)} 个 article 元素")

    tweets_from_articles = []
    for idx, article in enumerate(articles):
        text = article.get_text(strip=True, separator=" ")
        if len(text) > 50:
            tweets_from_articles.append({
                'id': idx + 1,
                'text': text[:500],  # 限制长度
                'source': 'article_element'
            })

    # 提取方法 2: 查找链接
    print("\n🔍 方法 2: 查找推文链接...")
    links = soup.find_all('a', href=True)
    tweet_links = []
    for link in links:
        href = link.get('href', '')
        if '/status/' in href:
            full_url = 'https://twitter.com' + href if href.startswith('/') else href
            tweet_links.append(full_url)

    tweet_links = list(set(tweet_links))  # 去重
    print(f"   找到 {len(tweet_links)} 个推文链接")

    # 提取方法 3: 查找文本内容
    print("\n🔍 方法 3: 提取文本段落...")

    # 获取所有文本
    all_text = soup.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in all_text.split('\n') if line.strip()]

    # 过滤出可能是推文的文本（长度适中的行）
    possible_tweets = []
    for line in lines:
        if 50 < len(line) < 500:  # 推文长度通常在这个范围
            possible_tweets.append(line)

    print(f"   找到 {len(possible_tweets)} 条可能的推文文本")

    # 提取方法 4: 使用正则表达式
    print("\n🔍 方法 4: 正则表达式提取...")

    # 查找常见的推文模式
    patterns = [
        r'"text":"([^"]{50,500})"',  # JSON 中的文本
        r'data-text="([^"]{50,500})"',  # data 属性
    ]

    regex_results = []
    for pattern in patterns:
        matches = re.findall(pattern, html)
        regex_results.extend(matches)

    print(f"   找到 {len(regex_results)} 条匹配项")

    # 合并所有结果
    all_results = {
        'articles': tweets_from_articles,
        'links': tweet_links,
        'text_lines': possible_tweets[:20],  # 只取前20条
        'regex_matches': regex_results[:20],
    }

    return all_results


def save_results(results, output_prefix="extracted"):
    """保存提取结果"""

    # 保存 JSON
    json_file = f"{output_prefix}_data.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n💾 JSON 已保存: {json_file}")

    # 保存纯文本
    text_file = f"{output_prefix}_text.txt"
    with open(text_file, "w", encoding="utf-8") as f:
        f.write("=== 从 Articles 提取的内容 ===\n\n")
        for tweet in results['articles']:
            f.write(f"[{tweet['id']}] {tweet['text']}\n\n")

        f.write("\n\n=== 推文链接 ===\n\n")
        for link in results['links']:
            f.write(f"{link}\n")

        f.write("\n\n=== 文本段落 ===\n\n")
        for idx, line in enumerate(results['text_lines'], 1):
            f.write(f"[{idx}] {line}\n\n")

    print(f"📄 纯文本已保存: {text_file}")

    # 打印摘要
    print("\n📊 提取结果摘要:")
    print(f"   Articles: {len(results['articles'])} 条")
    print(f"   链接: {len(results['links'])} 个")
    print(f"   文本行: {len(results['text_lines'])} 行")
    print(f"   正则匹配: {len(results['regex_matches'])} 条")

    # 显示预览
    if results['articles']:
        print("\n📝 Article 内容预览:")
        for tweet in results['articles'][:3]:
            print(f"\n   [{tweet['id']}] {tweet['text'][:150]}...")

    if results['text_lines']:
        print("\n📝 文本行预览:")
        for idx, line in enumerate(results['text_lines'][:3], 1):
            print(f"\n   [{idx}] {line[:150]}...")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 extract_from_html.py <html_file>")
        print("\n示例:")
        print("  python3 extract_from_html.py debug_twitter_AI.html")
        sys.exit(1)

    html_file = sys.argv[1]

    print("="*70)
    print("🔧 Twitter HTML 内容提取工具")
    print("="*70)

    try:
        results = extract_tweets_from_html_file(html_file)

        # 保存结果
        output_prefix = html_file.replace('.html', '').replace('debug_', 'extracted_')
        save_results(results, output_prefix)

        print("\n✅ 提取完成！")
        print(f"\n💡 提示:")
        print(f"   - 查看 JSON: cat {output_prefix}_data.json | jq")
        print(f"   - 查看文本: cat {output_prefix}_text.txt")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
