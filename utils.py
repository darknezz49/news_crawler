import re
import hashlib
import random
from datetime import datetime

# 手动定义一些 User-Agent
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15',
]


def get_random_user_agent():
    """获取随机User-Agent"""
    return random.choice(USER_AGENTS)


def clean_text(text):
    """清理文本"""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text.strip())
    return text


def generate_id(title, source):
    """生成唯一ID"""
    content = f"{title}_{source}_{datetime.now().strftime('%Y%m%d')}"
    return hashlib.md5(content.encode()).hexdigest()[:8]


def format_time(time_str):
    """格式化时间"""
    if not time_str:
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    time_patterns = [
        r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})',
        r'(\d{2}-\d{2} \d{2}:\d{2})',
        r'(\d{1,2}小时前)',
        r'(\d{1,2}分钟前)'
    ]

    for pattern in time_patterns:
        match = re.search(pattern, time_str)
        if match:
            return match.group(1)

    return time_str


def is_duplicate_news(title, existing_titles):
    """检查是否重复新闻"""
    clean_title = clean_text(title).lower()
    for existing_title in existing_titles:
        existing_clean = clean_text(existing_title).lower()
        similarity = len(set(clean_title) & set(existing_clean)) / max(len(clean_title), len(existing_clean))
        if similarity > 0.8:
            return True
    return False