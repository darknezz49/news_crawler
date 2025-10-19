import time
import schedule
from crawler import NewsCrawler
from datetime import datetime
import sys


def main():
    """主函数"""
    crawler = NewsCrawler()

    print("=" * 50)
    print("       智能新闻聚合爬虫 (纯Python版本)")
    print("=" * 50)
    print("说明: 这个版本只使用纯Python库，无需C++编译环境")

    while True:
        print("\n请选择操作:")
        print("1. 立即爬取新闻")
        print("2. 设置定时爬取")
        print("3. 查看使用说明")
        print("4. 退出程序")

        choice = input("请输入选择 (1/2/3/4): ").strip()

        if choice == '1':
            print("\n开始爬取新闻...")
            articles = crawler.crawl_all_sources()

            if articles:
                # 生成带时间戳的文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                csv_filename = f"news_{timestamp}.csv"
                json_filename = f"news_{timestamp}.json"

                # 保存文件
                crawler.save_to_csv(articles, csv_filename)
                crawler.save_to_json(articles, json_filename)

                # 显示新闻预览
                print("\n📰 最新新闻预览:")
                print("-" * 60)
                for i, article in enumerate(articles[:8], 1):
                    print(f"{i}. [{article['source']}] {article['title']}")
                    if article['publish_time']:
                        print(f"   时间: {article['publish_time']}")
                    if article['summary']:
                        print(f"   摘要: {article['summary'][:50]}...")
                    print(f"   链接: {article['link'][:80]}...")
                    print()

                print(f"✅ 爬取完成！共获取 {len(articles)} 条新闻")
                print(f"💾 数据已保存到: {csv_filename} 和 {json_filename}")
            else:
                print("❌ 没有获取到任何新闻数据")
                print("可能的原因:")
                print("  - 网络连接问题")
                print("  - 网站结构变化")
                print("  - 反爬虫机制")

        elif choice == '2':
            print("\n⏰ 定时爬取设置")
            print("-" * 30)
            print("1. 每小时爬取一次")
            print("2. 每3小时爬取一次")
            print("3. 每天特定时间爬取")
            print("4. 返回主菜单")

            schedule_choice = input("请选择: ").strip()

            if schedule_choice == '1':
                schedule.every().hour.do(run_scheduled_crawl)
                print("✅ 已设置每小时爬取一次")
            elif schedule_choice == '2':
                schedule.every(3).hours.do(run_scheduled_crawl)
                print("✅ 已设置每3小时爬取一次")
            elif schedule_choice == '3':
                time_str = input("请输入爬取时间 (格式: HH:MM, 如 09:00): ").strip()
                if ':' in time_str:
                    schedule.every().day.at(time_str).do(run_scheduled_crawl)
                    print(f"✅ 已设置每天 {time_str} 自动爬取")
                else:
                    print("❌ 时间格式错误，请使用 HH:MM 格式")
                    continue
            else:
                continue

            print("\n⏳ 定时任务已启动，程序将在后台运行...")
            print("💡 提示: 按 Ctrl+C 可停止定时任务")
            print("📁 每次爬取的结果会保存为带时间戳的新文件")

            try:
                while True:
                    schedule.run_pending()
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 定时任务已停止")
                schedule.clear()

        elif choice == '3':
            print("\n📖 使用说明:")
            print("-" * 40)
            print("1. 立即爬取: 立即从多个新闻网站获取最新新闻")
            print("2. 定时爬取: 设置自动爬取，适合长期监控")
            print("3. 数据保存: 结果会保存为CSV和JSON格式")
            print("4. 文件命名: 使用时间戳避免覆盖旧文件")
            print("\n📊 支持网站:")
            print("   - 新浪新闻 (news.sina.com.cn)")
            print("   - 网易新闻 (www.163.com)")
            print("\n⚠️  注意事项:")
            print("   - 请合理使用，避免频繁请求")
            print("   - 遵守网站 robots.txt 规则")
            print("   - 仅用于学习目的")

            input("\n按回车键返回主菜单...")

        elif choice == '4':
            print("\n👋 感谢使用！再见！")
            sys.exit(0)

        else:
            print("❌ 无效选择，请重新输入")


def run_scheduled_crawl():
    """定时爬取任务"""
    print(f"\n🕒 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 执行定时爬取...")

    crawler = NewsCrawler()
    articles = crawler.crawl_all_sources()

    if articles:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"news_auto_{timestamp}.csv"
        crawler.save_to_csv(articles, filename)
        print(f"✅ 定时爬取完成，保存到: {filename} (共 {len(articles)} 条新闻)")
    else:
        print("❌ 定时爬取未获取到数据")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 程序被用户中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 程序发生错误: {e}")
        print("💡 建议检查网络连接或稍后重试")
        sys.exit(1)