"""
GitHub API客户端模块
获取GitHub热门项目信息
"""

import requests
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass


@dataclass
class RepoInfo:
    """仓库信息"""
    name: str
    full_name: str
    description: str
    stars: int
    forks: int
    language: str
    url: str
    homepage: str
    topics: list[str]
    created_at: str
    updated_at: str


class GitHubClient:
    """GitHub API客户端"""

    BASE_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        """
        初始化客户端

        Args:
            token: GitHub个人访问令牌，可选但推荐（提高API限流）
        """
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitHub-Trending-Email-Bot"
        })

        if token:
            self.session.headers["Authorization"] = f"token {token}"

    def search_trending_repos(
        self,
        language: str = "",
        since: str = "weekly",
        top_n: int = 10
    ) -> list[RepoInfo]:
        """
        搜索热门仓库

        Args:
            language: 编程语言筛选，空字符串表示所有语言
            since: 时间范围，可选 daily/weekly/monthly
            top_n: 返回项目数量

        Returns:
            仓库信息列表
        """
        # 计算时间范围
        date_since = self._get_date_since(since)

        # 构建查询
        query_parts = [f"created:>{date_since}"]
        if language:
            query_parts.append(f"language:{language}")

        query = " ".join(query_parts)

        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": top_n
        }

        try:
            response = self.session.get(
                f"{self.BASE_URL}/search/repositories",
                params=params
            )
            response.raise_for_status()
            data = response.json()

            repos = []
            for item in data.get("items", [])[:top_n]:
                repo = RepoInfo(
                    name=item["name"],
                    full_name=item["full_name"],
                    description=item.get("description", "") or "",
                    stars=item["stargazers_count"],
                    forks=item["forks_count"],
                    language=item.get("language", "") or "",
                    url=item["html_url"],
                    homepage=item.get("homepage", "") or "",
                    topics=item.get("topics", []),
                    created_at=item["created_at"],
                    updated_at=item["updated_at"]
                )
                repos.append(repo)

            return repos

        except requests.exceptions.RequestException as e:
            print(f"GitHub API请求失败: {e}")
            raise

    def get_repo_details(self, owner: str, repo: str) -> Optional[dict]:
        """
        获取仓库详细信息

        Args:
            owner: 仓库所有者
            repo: 仓库名称

        Returns:
            仓库详细信息字典
        """
        try:
            response = self.session.get(
                f"{self.BASE_URL}/repos/{owner}/{repo}"
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取仓库详情失败: {e}")
            return None

    def get_rate_limit(self) -> dict:
        """
        获取API限流信息

        Returns:
            限流信息字典
        """
        try:
            response = self.session.get(f"{self.BASE_URL}/rate_limit")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"获取限流信息失败: {e}")
            return {}

    def _get_date_since(self, since: str) -> str:
        """
        计算日期范围

        Args:
            since: 时间范围标识

        Returns:
            日期字符串 (YYYY-MM-DD)
        """
        now = datetime.now()

        if since == "daily":
            date = now - timedelta(days=1)
        elif since == "weekly":
            date = now - timedelta(weeks=1)
        elif since == "monthly":
            date = now - timedelta(days=30)
        else:
            date = now - timedelta(weeks=1)

        return date.strftime("%Y-%m-%d")


def format_star_count(count: int) -> str:
    """
    格式化star数量

    Args:
        count: star数量

    Returns:
        格式化后的字符串
    """
    if count >= 1000:
        return f"{count / 1000:.1f}k"
    return str(count)
