"""
配置管理模块
从环境变量和配置文件加载配置
"""

import os
import json
from dataclasses import dataclass
from typing import Optional


@dataclass
class SMTPConfig:
    """SMTP配置"""
    server: str
    port: int
    username: str
    password: str
    use_tls: bool = True


@dataclass
class EmailConfig:
    """邮件配置"""
    sender: str
    receiver: str
    subject_prefix: str = "GitHub开源项目周报"


@dataclass
class GitHubConfig:
    """GitHub配置"""
    token: Optional[str] = None
    language: str = ""
    since: str = "weekly"


@dataclass
class ReportConfig:
    """报告配置"""
    top_n: int = 10
    include_stats: bool = True


@dataclass
class AppConfig:
    """应用配置"""
    smtp: SMTPConfig
    email: EmailConfig
    github: GitHubConfig
    report: ReportConfig


def load_config(config_path: Optional[str] = None) -> AppConfig:
    """
    加载配置

    优先级：环境变量 > 配置文件 > 默认值
    """
    # 默认配置
    config_data = {
        "smtp": {
            "server": "",
            "port": 587,
            "username": "",
            "password": "",
            "use_tls": True
        },
        "email": {
            "sender": "",
            "receiver": "",
            "subject_prefix": "GitHub开源项目周报"
        },
        "github": {
            "token": "",
            "language": "",
            "since": "weekly"
        },
        "report": {
            "top_n": 10,
            "include_stats": True
        }
    }

    # 从配置文件加载
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            file_config = json.load(f)
            _deep_update(config_data, file_config)

    # 从环境变量覆盖
    env_mapping = {
        "SMTP_SERVER": ("smtp", "server"),
        "SMTP_PORT": ("smtp", "port"),
        "SMTP_USERNAME": ("smtp", "username"),
        "SMTP_PASSWORD": ("smtp", "password"),
        "SMTP_USE_TLS": ("smtp", "use_tls"),
        "SENDER_EMAIL": ("email", "sender"),
        "RECEIVER_EMAIL": ("email", "receiver"),
        "SUBJECT_PREFIX": ("email", "subject_prefix"),
        "GITHUB_TOKEN": ("github", "token"),
        "GITHUB_LANGUAGE": ("github", "language"),
        "GITHUB_SINCE": ("github", "since"),
        "REPORT_TOP_N": ("report", "top_n"),
        "REPORT_INCLUDE_STATS": ("report", "include_stats"),
    }

    for env_var, (section, key) in env_mapping.items():
        value = os.environ.get(env_var)
        if value is not None:
            # 类型转换
            if key == "port" or key == "top_n":
                value = int(value)
            elif key == "use_tls" or key == "include_stats":
                value = value.lower() in ("true", "1", "yes")
            config_data[section][key] = value

    # 构建配置对象
    return AppConfig(
        smtp=SMTPConfig(**config_data["smtp"]),
        email=EmailConfig(**config_data["email"]),
        github=GitHubConfig(**config_data["github"]),
        report=ReportConfig(**config_data["report"])
    )


def _deep_update(base: dict, update: dict) -> dict:
    """深度更新字典"""
    for key, value in update.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_update(base[key], value)
        else:
            base[key] = value
    return base


def validate_config(config: AppConfig) -> list[str]:
    """
    验证配置

    返回错误列表，空列表表示配置有效
    """
    errors = []

    if not config.smtp.server:
        errors.append("SMTP服务器地址不能为空")

    if not config.smtp.username:
        errors.append("SMTP用户名不能为空")

    if not config.smtp.password:
        errors.append("SMTP密码不能为空")

    if not config.email.sender:
        errors.append("发件人邮箱不能为空")

    if not config.email.receiver:
        errors.append("收件人邮箱不能为空")

    if config.report.top_n < 1:
        errors.append("报告项目数量必须大于0")

    return errors
