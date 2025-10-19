# 新闻网站配置
NEWS_SOURCES = {
    "新浪新闻": {
        "url": "https://news.sina.com.cn",
        "selectors": {
            "articles": ".news-item",
            "title": "h2 a",
            "link": "h2 a",
            "time": ".time",
            "summary": ".intro"
        }
    },
    "网易新闻": {
        "url": "https://www.163.com",
        "selectors": {
            "articles": ".news_article",
            "title": "h3 a",
            "link": "h3 a",
            "time": ".post_time"
        }
    }
}

# 爬虫配置
CRAWLER_CONFIG = {
    "timeout": 10,
    "delay": 2,
    "max_retries": 3,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# 文件保存配置
OUTPUT_CONFIG = {
    "csv_path": "news_data.csv",
    "json_path": "news_data.json",
    "encoding": "utf-8-sig"
}