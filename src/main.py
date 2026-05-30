"""
主程序入口
整合各模块，执行邮件发送任务
"""

import sys
import argparse
import logging
from datetime import datetime
from pathlib import Path

from .config import load_config, validate_config
from .github_client import GitHubClient
from .email_sender import EmailSender
from .report_generator import ReportGenerator


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('github_trending.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="GitHub热门项目邮件推送系统"
    )
    parser.add_argument(
        "-c", "--config",
        help="配置文件路径",
        default="config.json"
    )
    parser.add_argument(
        "-n", "--top-n",
        type=int,
        help="获取项目数量",
        default=None
    )
    parser.add_argument(
        "-l", "--language",
        help="编程语言筛选",
        default=None
    )
    parser.add_argument(
        "-s", "--since",
        choices=["daily", "weekly", "monthly"],
        help="时间范围",
        default=None
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="模拟运行，不发送邮件"
    )

    args = parser.parse_args()

    try:
        # 加载配置
        logger.info("加载配置...")
        config = load_config(args.config)

        # 命令行参数覆盖
        if args.top_n:
            config.report.top_n = args.top_n
        if args.language:
            config.github.language = args.language
        if args.since:
            config.github.since = args.since

        # 验证配置
        errors = validate_config(config)
        if errors:
            for error in errors:
                logger.error(f"配置错误: {error}")
            sys.exit(1)

        # 初始化组件
        github_client = GitHubClient(config.github.token)
        email_sender = EmailSender(config.smtp, config.email)
        report_generator = ReportGenerator(
            str(Path(__file__).parent.parent / "templates")
        )

        # 获取热门项目
        logger.info(f"获取GitHub热门项目 (top {config.report.top_n})...")
        repos = github_client.search_trending_repos(
            language=config.github.language,
            since=config.github.since,
            top_n=config.report.top_n
        )

        if not repos:
            logger.warning("未找到任何项目")
            sys.exit(0)

        logger.info(f"成功获取 {len(repos)} 个项目")

        # 生成报告
        logger.info("生成报告...")
        week_number = datetime.now().isocalendar()[1]
        html_content, text_content = report_generator.generate_report(
            repos,
            week_number
        )

        # 发送邮件
        if args.dry_run:
            logger.info("模拟运行模式，跳过邮件发送")
            # 保存报告到文件
            report_file = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"报告已保存到: {report_file}")
        else:
            logger.info("发送邮件...")
            success = email_sender.send_report(
                week_number,
                html_content,
                text_content
            )

            if success:
                logger.info("邮件发送成功！")
            else:
                logger.error("邮件发送失败")
                sys.exit(1)

        # 显示API限流信息
        rate_limit = github_client.get_rate_limit()
        if rate_limit:
            core = rate_limit.get("resources", {}).get("core", {})
            remaining = core.get("remaining", "N/A")
            limit = core.get("limit", "N/A")
            logger.info(f"GitHub API限流: {remaining}/{limit}")

    except Exception as e:
        logger.error(f"程序执行失败: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
