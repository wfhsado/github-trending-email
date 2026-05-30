# GitHub热门项目邮件推送系统

每周自动获取GitHub上star数最高的开源项目，用中文介绍其功能和下载链接，并通过邮件推送到您的邮箱。

## ✨ 功能特点

- 📊 自动获取GitHub热门项目（按star数排序）
- 📧 发送精美的HTML格式周报邮件
- 🌍 支持按编程语言筛选
- ⏰ 每周自动运行（GitHub Actions）
- 📈 包含统计数据（总star数、语言分布等）
- 🔧 灵活的配置选项（环境变量/配置文件）

## 📸 邮件预览

邮件包含：
- 本周最受欢迎的10个开源项目
- 每个项目的描述、star数、fork数
- 项目仓库链接和主页链接
- 编程语言和标签信息
- 本周统计数据

## 🚀 快速开始

### 1. Fork或克隆此仓库

```bash
git clone https://github.com/yourusername/github-trending-email.git
cd github-trending-email
```

### 2. 配置GitHub Secrets

在仓库的 `Settings` > `Secrets and variables` > `Actions` 中添加以下secrets：

| Secret名称 | 说明 | 示例 |
|------------|------|------|
| `SMTP_SERVER` | SMTP服务器地址 | `smtp.qq.com` |
| `SMTP_PORT` | SMTP端口 | `587` |
| `SMTP_USERNAME` | 邮箱用户名 | `your-email@qq.com` |
| `SMTP_PASSWORD` | 邮箱密码/授权码 | `your-password` |
| `SMTP_USE_TLS` | 是否使用TLS | `true` |
| `SENDER_EMAIL` | 发件人邮箱 | `your-email@qq.com` |
| `RECEIVER_EMAIL` | 收件人邮箱 | `receiver@example.com` |
| `GITHUB_TOKEN` | GitHub令牌（可选） | `ghp_xxxxxxxxxxxx` |

### 3. 激活GitHub Actions

1. 进入仓库的 `Actions` 页面
2. 点击 `I understand my workflows, go ahead and enable them`
3. 工作流将在每周一自动运行

### 4. 手动测试

点击 `Actions` > `Weekly GitHub Trending Report` > `Run workflow` 手动触发一次测试。

## 📧 邮箱配置指南

### QQ邮箱

1. 登录QQ邮箱，进入 `设置` > `账户`
2. 开启 `POP3/SMTP服务`
3. 生成授权码
4. 使用授权码作为 `SMTP_PASSWORD`

### Gmail

1. 启用两步验证
2. 生成应用专用密码
3. 使用应用密码作为 `SMTP_PASSWORD`
4. SMTP服务器: `smtp.gmail.com`，端口: `587`

### 163邮箱

1. 登录163邮箱，进入 `设置` > `POP3/SMTP/IMAP`
2. 开启 `SMTP服务`
3. 生成授权码
4. SMTP服务器: `smtp.163.com`，端口: `25` 或 `465`

## 🔧 本地运行

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置

复制配置示例文件并编辑：

```bash
cp config.example.json config.json
# 编辑 config.json 填写你的配置
```

或使用环境变量：

```bash
export SMTP_SERVER=smtp.qq.com
export SMTP_PORT=587
export SMTP_USERNAME=your-email@qq.com
export SMTP_PASSWORD=your-password
export SENDER_EMAIL=your-email@qq.com
export RECEIVER_EMAIL=receiver@example.com
```

### 运行

```bash
# 正常运行
python -m src.main

# 模拟运行（不发送邮件）
python -m src.main --dry-run

# 自定义参数
python -m src.main --top-n 20 --language python --since monthly
```

## 📁 项目结构

```
github-trending-email/
├── .github/
│   └── workflows/
│       └── weekly_report.yml      # GitHub Actions配置
├── src/
│   ├── __init__.py
│   ├── config.py                 # 配置管理
│   ├── github_client.py          # GitHub API客户端
│   ├── email_sender.py           # 邮件发送模块
│   ├── report_generator.py       # 报告生成器
│   └── main.py                   # 主程序
├── templates/
│   └── email_template.html       # 邮件HTML模板
├── requirements.txt              # Python依赖
├── config.example.json           # 配置示例
└── README.md                     # 项目说明
```

## 🔑 获取GitHub Token（可选）

GitHub Token可以提高API请求限制，避免被限流：

1. 访问 https://github.com/settings/tokens
2. 点击 `Generate new token`
3. 选择 `repo` 权限
4. 生成并复制token
5. 添加到GitHub Secrets中的 `GITHUB_TOKEN`

## ⏰ 定时任务说明

默认配置为每周一早上9点UTC（北京时间下午5点）运行。

如需修改时间，编辑 `.github/workflows/weekly_report.yml` 中的cron表达式：

```yaml
schedule:
  - cron: '0 9 * * 1'  # 分 时 日 月 周
```

常用cron示例：
- `0 9 * * 1` - 每周一9点
- `0 9 * * 1,4` - 每周一和周四9点
- `0 9 1 * *` - 每月1号9点

## 🐛 故障排除

### 邮件发送失败

1. 检查SMTP配置是否正确
2. 确认邮箱已开启SMTP服务
3. 检查授权码是否正确
4. 查看 `github_trending.log` 日志文件

### GitHub API限流

1. 配置GitHub Token提高限制
2. 检查API使用情况：`https://api.github.com/rate_limit`

### GitHub Actions未运行

1. 确认Actions已启用
2. 检查仓库是否为私有（私有仓库有免费额度限制）
3. 查看Actions运行日志

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📮 联系方式

如有问题，请提交Issue或联系维护者。
