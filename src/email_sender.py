"""
邮件发送模块
负责构建和发送HTML格式的邮件
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate
from typing import Optional

from .config import SMTPConfig, EmailConfig


class EmailSender:
    """邮件发送器"""

    def __init__(self, smtp_config: SMTPConfig, email_config: EmailConfig):
        """
        初始化邮件发送器

        Args:
            smtp_config: SMTP配置
            email_config: 邮件配置
        """
        self.smtp_config = smtp_config
        self.email_config = email_config

    def send_email(
        self,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """
        发送邮件

        Args:
            subject: 邮件主题
            html_content: HTML格式的邮件内容
            text_content: 纯文本格式的邮件内容（可选，作为备用）

        Returns:
            发送是否成功
        """
        # 创建邮件
        msg = MIMEMultipart("alternative")
        msg["From"] = self.email_config.sender
        msg["To"] = self.email_config.receiver
        msg["Date"] = formatdate(localtime=True)
        msg["Subject"] = subject

        # 添加纯文本版本（如果有）
        if text_content:
            part1 = MIMEText(text_content, "plain", "utf-8")
            msg.attach(part1)

        # 添加HTML版本
        part2 = MIMEText(html_content, "html", "utf-8")
        msg.attach(part2)

        # 发送邮件
        try:
            # 连接SMTP服务器
            port = self.smtp_config.port

            # 端口465使用SSL直接连接
            if port == 465:
                server = smtplib.SMTP_SSL(
                    self.smtp_config.server,
                    port
                )
            # 端口25或587使用STARTTLS
            elif self.smtp_config.use_tls:
                server = smtplib.SMTP(
                    self.smtp_config.server,
                    port
                )
                server.starttls()
            # 其他情况使用SSL
            else:
                server = smtplib.SMTP_SSL(
                    self.smtp_config.server,
                    port
                )

            # 登录
            server.login(
                self.smtp_config.username,
                self.smtp_config.password
            )

            # 发送
            server.sendmail(
                self.email_config.sender,
                self.email_config.receiver,
                msg.as_string()
            )

            # 关闭连接
            server.quit()

            print(f"邮件发送成功: {subject}")
            return True

        except smtplib.SMTPException as e:
            print(f"SMTP错误: {e}")
            return False
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False

    def send_report(
        self,
        week_number: int,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """
        发送周报

        Args:
            week_number: 周数
            html_content: HTML格式的报告内容
            text_content: 纯文本格式的报告内容

        Returns:
            发送是否成功
        """
        subject = f"{self.email_config.subject_prefix} ({datetime.now().year}年第{week_number}周)"
        return self.send_email(subject, html_content, text_content)


# 导入datetime
from datetime import datetime
