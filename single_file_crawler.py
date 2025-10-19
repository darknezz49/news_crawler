import requests
import json
import csv
import time
import re
from datetime import datetime
import random


class SimpleNewsCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/91.0.864.59'
        ]

    def get_random_agent(self):
        return random.choice(self.user_agents)

    def clean_text(self, text):
        """清理文本"""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text.strip())
        return text

    def fetch_news(self, url, source_name):
        """获取新闻数据"""
        try:
            headers = {'User-Agent': self.get_random_agent()}
            print(f"正在爬取 {source_name}...")

            response = self.session.get(url, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"请求失败: {response.status_code}")
                return []

            # 使用正则表达式提取新闻标题和链接
            news_data = []

            # 查找所有链接
            link_pattern = r'<a\s+[^>]*href="([^"]*)"[^>]*>([^<]+)</a>'
            matches = re.finditer(link_pattern, response.text)

            for match in matches:
                link, title = match.groups()
                title = self.clean_text(title)

                # 过滤条件：标题长度合适，包含中文，链接有效
                if (10 <= len(title) <= 100 and
                        re.search(r'[\u4e00-\u9fff]', title) and
                        link.startswith('http') and
                        any(keyword in title.lower() for keyword in ['新闻', '报道', '讯', '消息'])):

                    news_item = {
                        'title': title,
                        'link': link,
                        'source': source_name,
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    news_data.append(news_item)

                    if len(news_data) >= 10:  # 每个源只取10条
                        break

            print(f"从 {source_name} 获取 {len(news_data)} 条新闻")
            return news_data

        except Exception as e:
            print(f"爬取 {source_name} 失败: {e}")
            return []

    def save_to_csv(self, news_data, filename="news.csv"):
        """保存到CSV"""
        if not news_data:
            print("没有数据可保存")
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=news_data[0].keys())
                writer.writeheader()
                writer.writerows(news_data)
            print(f"数据已保存到: {filename}")
        except Exception as e:
            print(f"保存失败: {e}")

    def run(self):
        """运行爬虫"""
        print("=" * 50)
        print("       简易新闻爬虫")
        print("=" * 50)

        all_news = []

        # 爬取多个新闻源
        news_sources = [
            ("新浪新闻", "https://news.sina.com.cn"),
            ("网易新闻", "https://www.163.com"),
        ]

        for source_name, url in news_sources:
            news = self.fetch_news(url, source_name)
            all_news.extend(news)
            time.sleep(2)  # 礼貌延迟

        if all_news:
            print(f"\n总计获取 {len(all_news)} 条新闻")

            # 显示前5条
            print("\n最新新闻预览:")
            for i, news in enumerate(all_news[:5], 1):
                print(f"{i}. [{news['source']}] {news['title']}")

            # 保存文件
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            self.save_to_csv(all_news, f"news_{timestamp}.csv")

            # 同时保存JSON
            try:
                json_filename = f"news_{timestamp}.json"
                with open(json_filename, 'w', encoding='utf-8') as f:
                    json.dump(all_news, f, ensure_ascii=False, indent=2)
                print(f"数据也保存到: {json_filename}")
            except Exception as e:
                print(f"保存JSON失败: {e}")
        else:
            print("没有获取到任何新闻")


if __name__ == "__main__":
    crawler = SimpleNewsCrawler()
    crawler.run()