import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
from bs4 import BeautifulSoup
import json
import csv
import threading
import time
import re
from datetime import datetime
import random


class NewsCrawlerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("新闻爬虫 GUI 版本")
        self.root.geometry("800x600")

        self.is_crawling = False
        self.crawled_news = []

        self.setup_ui()

    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="新闻爬虫", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)

        # 新闻源选择
        source_frame = ttk.LabelFrame(main_frame, text="新闻源选择", padding="10")
        source_frame.pack(fill=tk.X, pady=5)

        self.sina_var = tk.BooleanVar(value=True)
        self.news_163_var = tk.BooleanVar(value=True)

        ttk.Checkbutton(source_frame, text="新浪新闻", variable=self.sina_var).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(source_frame, text="网易新闻", variable=self.news_163_var).pack(side=tk.LEFT, padx=10)

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)

        self.start_btn = ttk.Button(button_frame, text="开始爬取", command=self.start_crawl)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(button_frame, text="停止", command=self.stop_crawl, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.save_btn = ttk.Button(button_frame, text="保存结果", command=self.save_results)
        self.save_btn.pack(side=tk.LEFT, padx=5)

        self.clear_btn = ttk.Button(button_frame, text="清空", command=self.clear_results)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        # 状态显示
        self.status_label = ttk.Label(button_frame, text="就绪")
        self.status_label.pack(side=tk.RIGHT, padx=10)

        # 结果显示区域
        result_frame = ttk.LabelFrame(main_frame, text="爬取结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, font=("Consolas", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # 统计信息
        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(fill=tk.X, pady=5)

        self.stats_label = ttk.Label(stats_frame, text="总计: 0 条新闻")
        self.stats_label.pack(side=tk.LEFT)

    def start_crawl(self):
        if not (self.sina_var.get() or self.news_163_var.get()):
            messagebox.showwarning("警告", "请至少选择一个新闻源")
            return

        self.is_crawling = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "开始爬取新闻...\n\n")

        thread = threading.Thread(target=self.crawl_news)
        thread.daemon = True
        thread.start()

    def stop_crawl(self):
        self.is_crawling = False
        self.status_label.config(text="已停止")

    def clear_results(self):
        self.result_text.delete(1.0, tk.END)
        self.crawled_news = []
        self.stats_label.config(text="总计: 0 条新闻")

    def save_results(self):
        if not self.crawled_news:
            messagebox.showwarning("警告", "没有数据可保存")
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"news_{timestamp}.csv"

        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['source', 'title', 'link', 'time'])
                writer.writeheader()
                writer.writerows(self.crawled_news)
            messagebox.showinfo("成功", f"数据已保存到: {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def crawl_news(self):
        all_news = []
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        ]

        try:
            # 爬取新浪新闻
            if self.sina_var.get() and self.is_crawling:
                self.status_label.config(text="正在爬取新浪新闻...")
                sina_news = self.crawl_sina(user_agents)
                all_news.extend(sina_news)
                self.result_text.insert(tk.END, f"新浪新闻: 获取 {len(sina_news)} 条\n")
                time.sleep(1)

            # 爬取网易新闻
            if self.news_163_var.get() and self.is_crawling:
                self.status_label.config(text="正在爬取网易新闻...")
                news_163 = self.crawl_163(user_agents)
                all_news.extend(news_163)
                self.result_text.insert(tk.END, f"网易新闻: 获取 {len(news_163)} 条\n")

            if self.is_crawling:
                self.status_label.config(text=f"完成! 共 {len(all_news)} 条新闻")
                self.result_text.insert(tk.END, f"\n爬取完成! 共获取 {len(all_news)} 条新闻\n")

        except Exception as e:
            self.result_text.insert(tk.END, f"错误: {e}\n")

        finally:
            self.is_crawling = False
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            self.crawled_news = all_news
            self.stats_label.config(text=f"总计: {len(all_news)} 条新闻")

    def crawl_sina(self, user_agents):
        news_list = []
        try:
            headers = {'User-Agent': random.choice(user_agents)}
            response = requests.get('https://news.sina.com.cn', headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            # 查找新闻链接
            for a_tag in soup.find_all('a', href=True):
                if not self.is_crawling:
                    break

                title = a_tag.get_text().strip()
                link = a_tag['href']

                if (len(title) > 10 and
                        any(word in title for word in ['新闻', '报道']) and
                        link.startswith('http')):

                    news_item = {
                        'source': '新浪新闻',
                        'title': title,
                        'link': link,
                        'time': datetime.now().strftime('%H:%M:%S')
                    }

                    news_list.append(news_item)
                    self.display_news(news_item)

                    if len(news_list) >= 10:
                        break

        except Exception as e:
            self.result_text.insert(tk.END, f"新浪新闻爬取失败: {e}\n")

        return news_list

    def crawl_163(self, user_agents):
        news_list = []
        try:
            headers = {'User-Agent': random.choice(user_agents)}
            response = requests.get('https://www.163.com', headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            for a_tag in soup.find_all('a', href=True):
                if not self.is_crawling:
                    break

                title = a_tag.get_text().strip()
                link = a_tag['href']

                if (len(title) > 8 and
                        '163.com' in link and
                        link.startswith('http')):

                    news_item = {
                        'source': '网易新闻',
                        'title': title,
                        'link': link,
                        'time': datetime.now().strftime('%H:%M:%S')
                    }

                    news_list.append(news_item)
                    self.display_news(news_item)

                    if len(news_list) >= 10:
                        break

        except Exception as e:
            self.result_text.insert(tk.END, f"网易新闻爬取失败: {e}\n")

        return news_list

    def display_news(self, news_item):
        self.result_text.insert(tk.END, f"【{news_item['source']}】 {news_item['title']}\n")
        self.result_text.insert(tk.END, f"链接: {news_item['link']}\n")
        self.result_text.insert(tk.END, "-" * 50 + "\n")
        self.result_text.see(tk.END)
        self.root.update()


def main():
    root = tk.Tk()
    app = NewsCrawlerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()