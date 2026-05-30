"""
报告生成器模块
将GitHub数据转换为中文报告
"""

from datetime import datetime
from typing import Optional
from jinja2 import Environment, FileSystemLoader

from .github_client import RepoInfo, format_star_count


class ReportGenerator:
    """报告生成器"""

    def __init__(self, template_dir: str = "templates"):
        """
        初始化报告生成器

        Args:
            template_dir: 模板目录
        """
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=True
        )
        self.template = self.env.get_template("email_template.html")

    def generate_report(
        self,
        repos: list[RepoInfo],
        week_number: Optional[int] = None
    ) -> tuple[str, str]:
        """
        生成报告

        Args:
            repos: 仓库信息列表
            week_number: 周数，None则自动计算

        Returns:
            (HTML内容, 纯文本内容) 元组
        """
        if week_number is None:
            week_number = datetime.now().isocalendar()[1]

        # 准备模板数据
        repos_data = []
        for i, repo in enumerate(repos, 1):
            repos_data.append({
                "rank": i,
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description or "暂无描述",
                "stars": repo.stars,
                "stars_formatted": format_star_count(repo.stars),
                "forks": repo.forks,
                "forks_formatted": format_star_count(repo.forks),
                "language": repo.language or "未知",
                "url": repo.url,
                "homepage": repo.homepage,
                "topics": repo.topics[:5],  # 最多显示5个标签
            })

        # 计算统计数据
        total_stars = sum(repo.stars for repo in repos)
        languages = {}
        for repo in repos:
            if repo.language:
                languages[repo.language] = languages.get(repo.language, 0) + 1

        most_popular_language = max(languages.items(), key=lambda x: x[1])[0] if languages else "未知"

        stats = {
            "total_stars": total_stars,
            "total_stars_formatted": format_star_count(total_stars),
            "total_repos": len(repos),
            "most_popular_language": most_popular_language,
            "language_count": len(languages),
        }

        # 渲染HTML
        html_content = self.template.render(
            year=datetime.now().year,
            week_number=week_number,
            repos=repos_data,
            stats=stats,
            generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        # 生成纯文本版本
        text_content = self._generate_text_report(repos_data, stats, week_number)

        return html_content, text_content

    def _generate_text_report(
        self,
        repos_data: list[dict],
        stats: dict,
        week_number: int
    ) -> str:
        """
        生成纯文本报告

        Args:
            repos_data: 仓库数据列表
            stats: 统计数据
            week_number: 周数

        Returns:
            纯文本报告内容
        """
        lines = [
            f"GitHub开源项目周报 ({datetime.now().year}年第{week_number}周)",
            "=" * 50,
            "",
            f"本周最受欢迎的{len(repos_data)}个开源项目：",
            ""
        ]

        for repo in repos_data:
            lines.append(f"{repo['rank']}. {repo['name']} ⭐ {repo['stars_formatted']} stars")
            lines.append(f"   描述: {repo['description']}")
            lines.append(f"   链接: {repo['url']}")
            if repo['homepage']:
                lines.append(f"   主页: {repo['homepage']}")
            lines.append(f"   语言: {repo['language']}")
            lines.append("")

        lines.extend([
            "📈 本周数据统计：",
            f"- 总star数: {stats['total_stars_formatted']}",
            f"- 项目数量: {stats['total_repos']}",
            f"- 最受欢迎语言: {stats['most_popular_language']}",
            f"- 涉及语言数: {stats['language_count']}",
            "",
            "—" * 50,
            "此报告由GitHub热门项目推送系统自动生成",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ])

        return "\n".join(lines)
