import requests
from bs4 import BeautifulSoup  # 使用 html.parser 而不是 lxml
import time
import json
import csv
from datetime import datetime
from utils import get_random_user_agent, clean_text, generate_id, format_time, is_duplicate_news


class NewsCrawler:
    def __init__(self):
        self.session = requests.Session()
        self.crawled_data = []
        self.existing_titles = set()

    def fetch_page(self, url: str, retries: int = 3) -> str:
        """获取网页内容"""
        headers = {
            'User-Agent': get_random_user_agent(),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Connection': 'keep-alive',
        }

        for attempt in range(retries):
            try:
                response = self.session.get(url, headers=headers, timeout=10)
                response.raise_for_status()
                response.encoding = 'utf-8'
                return response.text

            except requests.exceptions.RequestException as e:
                print(f"请求失败 ({attempt + 1}/{retries}): {e}")
                if attempt < retries - 1:
                    time.sleep(2)
                else:
                    print(f"最终失败: {url}")
                    return ""

    def parse_news_sina(self, html: str):
        """解析新浪新闻"""
        # 使用 html.parser 而不是 lxml
        soup = BeautifulSoup(html, 'html.parser')
        articles = []

        # 更通用的选择器
        news_items = soup.find_all(['div', 'li'], class_=lambda x: x and any(
            word in str(x).lower() for word in ['news', 'item', 'article']))

        for item in news_items[:15]:
            try:
                title_elem = item.find('a')
                if not title_elem:
                    continue

                title = clean_text(title_elem.get_text())
                link = title_elem.get('href', '')

                if link and link.startswith('/'):
                    link = 'https://news.sina.com.cn' + link
                elif link and not link.startswith('http'):
                    link = 'https://news.sina.com.cn/' + link

                # 查找时间信息
                time_elem = item.find(['span', 'time'], class_=lambda x: x and 'time' in str(x).lower())
                publish_time = format_time(time_elem.get_text() if time_elem else "")

                if title and link.startswith('http'):
                    news_item = {
                        'id': generate_id(title, 'sina'),
                        'title': title,
                        'link': link,
                        'source': '新浪新闻',
                        'publish_time': publish_time,
                        'summary': '',
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }

                    if not is_duplicate_news(title, self.existing_titles):
                        articles.append(news_item)
                        self.existing_titles.add(title)

            except Exception as e:
                continue

        return articles

    def parse_news_163(self, html: str):
        """解析网易新闻"""
        soup = BeautifulSoup(html, 'html.parser')
        articles = []

        news_items = soup.find_all(['div', 'li'], class_=lambda x: x and any(
            word in str(x).lower() for word in ['news', 'item', 'article']))

        for item in news_items[:15]:
            try:
                title_elem = item.find('a')
                if not title_elem:
                    continue

                title = clean_text(title_elem.get_text())
                link = title_elem.get('href', '')

                if link and link.startswith('/'):
                    link = 'https://www.163.com' + link
                elif link and not link.startswith('http'):
                    link = 'https://www.163.com/' + link

                time_elem = item.find(['span', 'time'], class_=lambda x: x and 'time' in str(x).lower())
                publish_time = format_time(time_elem.get_text() if time_elem else "")

                if title and link.startswith('http'):
                    news_item = {
                        'id': generate_id(title, '163'),
                        'title': title,
                        'link': link,
                        'source': '网易新闻',
                        'publish_time': publish_time,
                        'summary': '',
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }

                    if not is_duplicate_news(title, self.existing_titles):
                        articles.append(news_item)
                        self.existing_titles.add(title)

            except Exception as e:
                continue

        return articles

    def crawl_all_sources(self):
        """爬取所有新闻源"""
        all_articles = []

        print("开始爬取新闻...")

        print("正在爬取新浪新闻...")
        sina_html = self.fetch_page('https://news.sina.com.cn')
        if sina_html:
            sina_articles = self.parse_news_sina(sina_html)
            all_articles.extend(sina_articles)
            print(f"从新浪新闻获取 {len(sina_articles)} 条新闻")
            time.sleep(2)

        print("正在爬取网易新闻...")
        wangyi_html = self.fetch_page('https://www.163.com')
        if wangyi_html:
            wangyi_articles = self.parse_news_163(wangyi_html)
            all_articles.extend(wangyi_articles)
            print(f"从网易新闻获取 {len(wangyi_articles)} 条新闻")
            time.sleep(2)

        print(f"总计获取 {len(all_articles)} 条新闻")
        return all_articles

    def save_to_csv(self, articles, filename="news_data.csv"):
        """保存到CSV文件（不使用pandas）"""
        if not articles:
            print("没有数据可保存")
            return

        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                if articles:
                    # 获取表头
                    fieldnames = articles[0].keys()
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    for article in articles:
                        writer.writerow(article)
            print(f"数据已保存到: {filename} (共 {len(articles)} 条记录)")
        except Exception as e:
            print(f"保存CSV失败: {e}")

    def save_to_json(self, articles, filename="news_data.json"):
        """保存到JSON文件"""
        if not articles:
            print("没有数据可保存")
            return

        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(articles, f, ensure_ascii=False, indent=2)
            print(f"数据已保存到: {filename}")
        except Exception as e:
            print(f"保存JSON失败: {e}")