"""
测试邮件发送脚本
用于验证邮件配置是否正确
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.config import load_config, validate_config
from src.github_client import GitHubClient
from src.email_sender import EmailSender
from src.report_generator import ReportGenerator


def test_email_sending():
    """测试邮件发送"""
    print("=" * 50)
    print("GitHub热门项目邮件推送系统 - 测试脚本")
    print("=" * 50)
    print()

    # 加载配置
    print("1. 加载配置...")
    config = load_config("config.json")

    # 验证配置
    errors = validate_config(config)
    if errors:
        print("配置错误:")
        for error in errors:
            print(f"  - {error}")
        print()
        print("请先配置 config.json 或设置环境变量")
        print("参考 config.example.json 文件")
        return False

    print("   配置验证通过!")
    print()

    # 获取GitHub项目
    print("2. 获取GitHub热门项目...")
    github_client = GitHubClient(config.github.token)
    try:
        repos = github_client.search_trending_repos(
            language=config.github.language,
            since=config.github.since,
            top_n=config.report.top_n
        )
        print(f"   成功获取 {len(repos)} 个项目")
    except Exception as e:
        print(f"   获取项目失败: {e}")
        return False
    print()

    # 生成报告
    print("3. 生成报告...")
    template_dir = str(project_root / "templates")
    report_generator = ReportGenerator(template_dir)

    from datetime import datetime
    week_number = datetime.now().isocalendar()[1]
    html_content, text_content = report_generator.generate_report(
        repos,
        week_number
    )
    print(f"   报告生成成功 (HTML: {len(html_content)} 字符)")
    print()

    # 保存报告副本
    report_file = f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"4. 报告已保存到: {report_file}")
    print()

    # 发送测试邮件
    print("5. 发送测试邮件...")
    email_sender = EmailSender(config.smtp, config.email)

    try:
        success = email_sender.send_report(
            week_number,
            html_content,
            text_content
        )

        if success:
            print("   ✅ 邮件发送成功!")
            print(f"   请检查收件箱: {config.email.receiver}")
        else:
            print("   ❌ 邮件发送失败")
            return False
    except Exception as e:
        print(f"   ❌ 邮件发送错误: {e}")
        return False

    print()
    print("=" * 50)
    print("测试完成!")
    print("=" * 50)
    return True


if __name__ == "__main__":
    success = test_email_sending()
    sys.exit(0 if success else 1)
