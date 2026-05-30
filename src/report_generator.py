"""
报告生成器模块
将GitHub数据转换为中文报告
"""

from datetime import datetime
from typing import Optional
from jinja2 import Environment, FileSystemLoader

from .github_client import RepoInfo, format_star_count


# 项目类型关键词映射
PROJECT_TYPE_KEYWORDS = {
    "ai": "AI人工智能",
    "machine-learning": "机器学习",
    "deep-learning": "深度学习",
    "llm": "大语言模型",
    "language-model": "语言模型",
    "transformer": "Transformer模型",
    "gpt": "GPT相关",
    "chatbot": "聊天机器人",
    "image-generation": "图像生成",
    "text-to-image": "文本生成图像",
    "nlp": "自然语言处理",
    "computer-vision": "计算机视觉",
    "data-science": "数据科学",
    "data-analysis": "数据分析",
    "visualization": "数据可视化",
    "dashboard": "仪表盘",
    "frontend": "前端开发",
    "backend": "后端开发",
    "fullstack": "全栈开发",
    "api": "API接口",
    "rest-api": "REST API",
    "graphql": "GraphQL",
    "web": "Web应用",
    "mobile": "移动应用",
    "ios": "iOS应用",
    "android": "Android应用",
    "flutter": "Flutter应用",
    "react": "React应用",
    "vue": "Vue应用",
    "angular": "Angular应用",
    "cli": "命令行工具",
    "terminal": "终端工具",
    "devops": "DevOps工具",
    "docker": "Docker相关",
    "kubernetes": "Kubernetes相关",
    "ci-cd": "CI/CD工具",
    "database": "数据库",
    "sql": "SQL数据库",
    "nosql": "NoSQL数据库",
    "redis": "Redis相关",
    "mongodb": "MongoDB相关",
    "security": "安全工具",
    "authentication": "认证工具",
    "encryption": "加密工具",
    "monitoring": "监控工具",
    "logging": "日志工具",
    "testing": "测试工具",
    "automation": "自动化工具",
    "scraping": "网络爬虫",
    "crawler": "爬虫工具",
    "markdown": "Markdown工具",
    "documentation": "文档工具",
    "editor": "编辑器",
    "ide": "IDE工具",
    "code-editor": "代码编辑器",
    "text-editor": "文本编辑器",
    "game": "游戏",
    "game-engine": "游戏引擎",
    "3d": "3D相关",
    "graphics": "图形处理",
    "video": "视频处理",
    "audio": "音频处理",
    "image": "图像处理",
    "pdf": "PDF工具",
    "excel": "Excel相关",
    "csv": "CSV处理",
    "json": "JSON处理",
    "xml": "XML处理",
    "http": "HTTP工具",
    "curl": "curl相关",
    "proxy": "代理工具",
    "vpn": "VPN工具",
    "ssh": "SSH工具",
    "ftp": "FTP工具",
    "email": "邮件工具",
    "calendar": "日历工具",
    "todo": "待办事项",
    "task-management": "任务管理",
    "project-management": "项目管理",
    "note-taking": "笔记工具",
    "knowledge-base": "知识库",
    "wiki": "Wiki工具",
    "blog": "博客",
    "cms": "内容管理系统",
    "ecommerce": "电商",
    "payment": "支付工具",
    "finance": "金融工具",
    "stock": "股票工具",
    "crypto": "加密货币",
    "blockchain": "区块链",
    "iot": "物联网",
    "embedded": "嵌入式开发",
    "raspberry-pi": "树莓派",
    "arduino": "Arduino",
    "robotics": "机器人",
    "drone": "无人机",
    "self-driving": "自动驾驶",
    "map": "地图工具",
    "geospatial": "地理空间",
    "weather": "天气工具",
    "news": "新闻聚合",
    "rss": "RSS工具",
    "social": "社交工具",
    "chat": "聊天工具",
    "messaging": "消息工具",
    "notification": "通知工具",
    "backup": "备份工具",
    "sync": "同步工具",
    "storage": "存储工具",
    "cloud": "云服务",
    "aws": "AWS相关",
    "azure": "Azure相关",
    "gcp": "Google Cloud相关",
    "serverless": "Serverless",
    "microservices": "微服务",
    "monolith": "单体应用",
    "architecture": "架构设计",
    "design-pattern": "设计模式",
    "clean-code": "代码规范",
    "refactoring": "重构工具",
    "code-review": "代码审查",
    "linter": "代码检查",
    "formatter": "代码格式化",
    "minifier": "代码压缩",
    "bundler": "打包工具",
    "compiler": "编译器",
    "interpreter": "解释器",
    "runtime": "运行时",
    "vm": "虚拟机",
    "jit": "JIT编译",
    "wasm": "WebAssembly",
    "llvm": "LLVM相关",
    "gcc": "GCC相关",
    "clang": "Clang相关",
    "rust": "Rust相关",
    "go": "Go相关",
    "python": "Python相关",
    "javascript": "JavaScript相关",
    "typescript": "TypeScript相关",
    "java": "Java相关",
    "csharp": "C#相关",
    "cpp": "C++相关",
    "c": "C语言相关",
    "swift": "Swift相关",
    "kotlin": "Kotlin相关",
    "ruby": "Ruby相关",
    "php": "PHP相关",
    "lua": "Lua相关",
    "perl": "Perl相关",
    "haskell": "Haskell相关",
    "elixir": "Elixir相关",
    "clojure": "Clojure相关",
    "scala": "Scala相关",
    "julia": "Julia相关",
    "matlab": "MATLAB相关",
    "r": "R语言相关",
    "sql": "SQL相关",
    "graphql": "GraphQL相关",
    "grpc": "gRPC相关",
    "protobuf": "Protobuf相关",
    "thrift": "Thrift相关",
    "avro": "Avro相关",
    "kafka": "Kafka相关",
    "rabbitmq": "RabbitMQ相关",
    "zeromq": "ZeroMQ相关",
    "websocket": "WebSocket相关",
    "sse": "Server-Sent Events相关",
    "socket": "Socket相关",
    "tcp": "TCP相关",
    "udp": "UDP相关",
    "http2": "HTTP/2相关",
    "http3": "HTTP/3相关",
    "quic": "QUIC协议相关",
    "tls": "TLS/SSL相关",
    "certificate": "证书工具",
    "oauth": "OAuth相关",
    "jwt": "JWT相关",
    "saml": "SAML相关",
    "ldap": "LDAP相关",
    "kerberos": "Kerberos相关",
    "cors": "CORS相关",
    "csrf": "CSRF防护",
    "xss": "XSS防护",
    "sql-injection": "SQL注入防护",
    "waf": "WAF相关",
    "firewall": "防火墙",
    "ids": "入侵检测",
    "ips": "入侵防御",
    "siem": "SIEM相关",
    "forensics": "取证工具",
    "malware": "恶意软件分析",
    "vulnerability": "漏洞扫描",
    "penetration-testing": "渗透测试",
    "ctf": "CTF工具",
    "reverse-engineering": "逆向工程",
    "debugger": "调试工具",
    "profiler": "性能分析",
    "benchmark": "基准测试",
    "stress-test": "压力测试",
    "load-testing": "负载测试",
    "chaos-engineering": "混沌工程",
    "resilience": "弹性设计",
    "fault-tolerance": "容错",
    "high-availability": "高可用",
    "disaster-recovery": "灾难恢复",
    "backup-restore": "备份恢复",
    "migration": "迁移工具",
    "upgrade": "升级工具",
    "deployment": "部署工具",
    "infrastructure": "基础设施",
    "configuration": "配置管理",
    "secret-management": "密钥管理",
    "vault": "密码库",
    "pki": "PKI相关",
    "ca": "证书颁发机构",
    "ssl-cert": "SSL证书",
    "https": "HTTPS相关",
    "cdn": "CDN相关",
    "load-balancer": "负载均衡",
    "reverse-proxy": "反向代理",
    "gateway": "网关",
    "service-mesh": "服务网格",
    "istio": "Istio相关",
    "envoy": "Envoy相关",
    "nginx": "Nginx相关",
    "apache": "Apache相关",
    "caddy": "Caddy相关",
    "traefik": "Traefik相关",
    "consul": "Consul相关",
    "etcd": "etcd相关",
    "zookeeper": "ZooKeeper相关",
    "eureka": "Eureka相关",
    "ribbon": "Ribbon相关",
    "hystrix": "Hystrix相关",
    "feign": "Feign相关",
    "turbine": "Turbine相关",
    "sleuth": "Sleuth相关",
    "zipkin": "Zipkin相关",
    "jaeger": "Jaeger相关",
    "prometheus": "Prometheus相关",
    "grafana": "Grafana相关",
    "datadog": "Datadog相关",
    "newrelic": "New Relic相关",
    "sentry": "Sentry相关",
    "elk": "ELK相关",
    "elasticsearch": "Elasticsearch相关",
    "logstash": "Logstash相关",
    "kibana": "Kibana相关",
    "fluentd": "Fluentd相关",
    "fluent-bit": "Fluent Bit相关",
    "loki": "Loki相关",
    "tempo": "Tempo相关",
    "mimir": "Mimir相关",
    "thanos": "Thanos相关",
    "cortex": "Cortex相关",
    "alertmanager": "Alertmanager相关",
    "pagerduty": "PagerDuty相关",
    "opsgenie": "OpsGenie相关",
    "victorops": "VictorOps相关",
    "incident-management": "事件管理",
    "on-call": "值班工具",
    "runbook": "操作手册",
    "playbook": "剧本工具",
    "status-page": "状态页",
    "uptime": "监控工具",
    "ping": "Ping工具",
    "traceroute": "路由追踪",
    "nslookup": "DNS查询",
    "dig": "DNS查询工具",
    "whois": "域名查询",
    "ssl-checker": "SSL检查",
    "security-scanner": "安全扫描",
    "vulnerability-scanner": "漏洞扫描",
    "network-scanner": "网络扫描",
    "port-scanner": "端口扫描",
    "web-scanner": "Web扫描",
    "code-scanner": "代码扫描",
    "sast": "静态分析",
    "dast": "动态分析",
    "iaa": "基础设施分析",
    " sca": "软件成分分析",
    "secret-scanner": "密钥扫描",
    "license-scanner": "许可证扫描",
    "sbom": "软件物料清单",
    "supply-chain": "供应链安全",
    "dependency-check": "依赖检查",
    "version-check": "版本检查",
    "update-checker": "更新检查",
    "changelog": "更新日志",
    "release-notes": "发布说明",
    "migration-guide": "迁移指南",
    "upgrade-guide": "升级指南",
    "installation": "安装指南",
    "setup": "设置指南",
    "configuration-guide": "配置指南",
    "user-guide": "用户指南",
    "developer-guide": "开发者指南",
    "api-reference": "API参考",
    "tutorial": "教程",
    "example": "示例",
    "sample": "示例代码",
    "demo": "演示",
    "playground": "在线演示",
    "sandbox": "沙箱环境",
    "online-editor": "在线编辑器",
    "repl": "REPL环境",
    "notebook": "笔记本",
    "jupyter": "Jupyter相关",
    "colab": "Google Colab相关",
    "kaggle": "Kaggle相关",
    "dataset": "数据集",
    "data-source": "数据源",
    "api-provider": "API提供者",
    "mock-api": "Mock API",
    "test-api": "测试API",
    "real-api": "真实API",
    "public-api": "公开API",
    "private-api": "私有API",
    "internal-api": "内部API",
    "external-api": "外部API",
    "third-party-api": "第三方API",
    "webhook": "Webhook工具",
    "callback": "回调工具",
    "event-driven": "事件驱动",
    "message-queue": "消息队列",
    "pub-sub": "发布订阅",
    "observer": "观察者模式",
    "mediator": "中介者模式",
    "chain-of-responsibility": "责任链模式",
    "command": "命令模式",
    "strategy": "策略模式",
    "state": "状态模式",
    "template-method": "模板方法",
    "factory": "工厂模式",
    "abstract-factory": "抽象工厂",
    "builder": "建造者模式",
    "prototype": "原型模式",
    "singleton": "单例模式",
    "adapter": "适配器模式",
    "bridge": "桥接模式",
    "composite": "组合模式",
    "decorator": "装饰器模式",
    "facade": "外观模式",
    "flyweight": "享元模式",
    "proxy": "代理模式",
}

# 语言描述映射
LANGUAGE_DESCRIPTIONS = {
    "Python": "Python是一种高级编程语言，以其简洁易读的语法和强大的库生态系统而闻名，广泛应用于数据分析、机器学习、Web开发和自动化脚本。",
    "JavaScript": "JavaScript是一种动态的、解释型的编程语言，主要用于Web前端开发，也可以通过Node.js用于后端开发。",
    "TypeScript": "TypeScript是JavaScript的超集，添加了静态类型检查和面向对象编程特性，提高了代码的可维护性和可靠性。",
    "Java": "Java是一种面向对象的编程语言，具有跨平台特性，广泛应用于企业级应用、Android开发和大数据处理。",
    "Go": "Go是Google开发的一种静态类型、编译型语言，以其高性能和并发处理能力而闻名，适用于云服务和系统编程。",
    "Rust": "Rust是一种系统编程语言，以内存安全性和高性能著称，广泛用于系统软件、WebAssembly和嵌入式开发。",
    "C++": "C++是一种高性能的编程语言，广泛用于系统软件、游戏开发、高性能计算和嵌入式系统。",
    "C": "C语言是一种通用的、过程式的编程语言，是许多现代编程语言的基础，广泛用于系统编程和嵌入式开发。",
    "C#": "C#是Microsoft开发的一种面向对象的编程语言，主要用于.NET平台开发、Windows应用和游戏开发（Unity）。",
    "Swift": "Swift是Apple开发的一种现代编程语言，用于iOS、macOS、watchOS和tvOS应用开发。",
    "Kotlin": "Kotlin是一种现代的、静态类型的编程语言，完全兼容Java，是Android官方推荐的开发语言。",
    "Ruby": "Ruby是一种动态的、面向对象的编程语言，以其优雅的语法和Rails框架而闻名，适用于Web开发。",
    "PHP": "PHP是一种服务器端的脚本语言，主要用于Web开发，是WordPress、Laravel等流行框架的基础。",
    "Lua": "Lua是一种轻量级的、嵌入式的脚本语言，广泛用于游戏开发、嵌入式系统和配置文件。",
    "Haskell": "Haskell是一种纯函数式编程语言，以其强大的类型系统和惰性求值而闻名，适用于学术研究和高性能计算。",
    "Scala": "Scala是一种多范式的编程语言，结合了面向对象和函数式编程特性，运行在JVM上，适用于大数据处理。",
    "R": "R是一种用于统计计算和图形的编程语言，广泛用于数据分析、机器学习和学术研究。",
    "Julia": "Julia是一种高性能的、动态类型的编程语言，专为科学计算和数值分析设计，具有接近C语言的性能。",
    "Dart": "Dart是Google开发的一种编程语言，主要用于Flutter框架开发跨平台移动应用。",
    "Elixir": "Elixir是一种函数式编程语言，运行在Erlang VM上，以其高并发和容错能力而闻名。",
    "Clojure": "Clojure是一种现代的、函数式的Lisp方言，运行在JVM上，适用于并发编程和数据处理。",
    "Perl": "Perl是一种通用的、解释型的编程语言，以其强大的文本处理能力而闻名，广泛用于系统管理和网络编程。",
    "Assembly": "汇编语言是一种低级编程语言，直接对应机器码，用于系统编程、嵌入式开发和性能关键的应用。",
}

# 项目类别描述
CATEGORY_DESCRIPTIONS = {
    "ai_ml": "这是一个基于AI和机器学习技术的项目，利用先进的算法和模型来解决复杂问题，为用户提供智能化的解决方案。",
    "web_dev": "这是一个Web开发相关的项目，提供了构建现代Web应用所需的工具、框架或库，帮助开发者提高开发效率。",
    "mobile_dev": "这是一个移动应用开发相关的项目，支持iOS和/或Android平台的原生或跨平台应用开发。",
    "devops": "这是一个DevOps工具，帮助开发团队实现持续集成、持续部署、自动化运维等现代化软件开发流程。",
    "data": "这是一个数据处理相关的项目，提供了数据收集、存储、分析、可视化等功能，帮助用户从数据中获取洞察。",
    "security": "这是一个安全工具，帮助用户保护系统、网络和数据安全，检测和防御各种安全威胁。",
    "database": "这是一个数据库相关的项目，提供了数据存储、查询、管理等功能，支持关系型或非关系型数据库。",
    "api": "这是一个API相关的项目，提供了构建、管理和使用API的工具和框架，支持RESTful、GraphQL等协议。",
    "cli": "这是一个命令行工具，为开发者提供了高效的命令行界面，简化日常开发任务和系统管理操作。",
    "editor": "这是一个编辑器或IDE相关的项目，提供了强大的代码编辑、调试、重构等功能，提高开发者的编码效率。",
    "library": "这是一个库或框架，提供了可复用的代码组件，帮助开发者快速构建应用程序。",
    "tool": "这是一个实用工具，帮助用户完成特定的任务或工作流程，提高工作效率。",
    "documentation": "这是一个文档相关的项目，提供了文档生成、管理、展示等功能，帮助团队维护高质量的项目文档。",
    "testing": "这是一个测试工具，提供了自动化测试、单元测试、集成测试等功能，帮助开发者保证代码质量。",
    "monitoring": "这是一个监控工具，帮助用户实时监控系统、应用、网络等的运行状态，及时发现和解决问题。",
    "cloud": "这是一个云服务相关的项目，提供了云部署、云管理、云优化等功能，支持AWS、Azure、GCP等云平台。",
    "game": "这是一个游戏相关的项目，提供了游戏开发引擎、工具、框架或资源，帮助开发者创建高质量的游戏。",
    "iot": "这是一个物联网相关的项目，提供了连接、管理和控制物联网设备的工具和平台。",
    "blockchain": "这是一个区块链相关的项目，提供了区块链开发、部署、交互等工具，支持去中心化应用开发。",
    "education": "这是一个教育相关的项目，提供了学习资源、教程、课程等，帮助用户学习新技能或知识。",
    "productivity": "这是一个提高生产力的工具，帮助用户管理任务、时间、笔记等，提高工作和生活效率。",
    "creative": "这是一个创意工具，提供了图像、视频、音频、设计等创作功能，帮助用户表达创意。",
    "finance": "这是一个金融相关的项目，提供了金融分析、交易、管理等功能，帮助用户进行投资和财务管理。",
    "social": "这是一个社交相关的项目，提供了社交网络、社区、协作等功能，帮助用户建立联系和分享信息。",
    "news": "这是一个新闻相关的项目，提供了新闻聚合、阅读、分享等功能，帮助用户获取最新资讯。",
}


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
            # 生成详细的中文介绍
            detailed_intro = self._generate_detailed_intro(repo)

            repos_data.append({
                "rank": i,
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description or "暂无描述",
                "detailed_intro": detailed_intro,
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

    def _generate_detailed_intro(self, repo: RepoInfo) -> str:
        """
        生成项目的详细中文介绍

        Args:
            repo: 仓库信息

        Returns:
            详细的中文介绍
        """
        parts = []

        # 1. 基本介绍
        if repo.description:
            parts.append(repo.description)
        else:
            parts.append("一个优秀的开源项目")

        # 2. 根据语言描述特点
        if repo.language and repo.language in LANGUAGE_DESCRIPTIONS:
            lang_desc = LANGUAGE_DESCRIPTIONS[repo.language]
            parts.append(f"项目使用{repo.language}开发，{lang_desc}")

        # 3. 根据标签识别项目类型
        project_types = []
        for topic in repo.topics:
            if topic in PROJECT_TYPE_KEYWORDS:
                project_types.append(PROJECT_TYPE_KEYWORDS[topic])

        if project_types:
            types_str = "、".join(project_types[:3])
            parts.append(f"项目类型：{types_str}")

        # 4. 根据star数评价项目
        if repo.stars >= 10000:
            parts.append("⭐ 这是一个非常受欢迎的项目，拥有超过1万颗星，得到了社区的广泛认可")
        elif repo.stars >= 5000:
            parts.append("⭐ 这是一个热门项目，拥有超过5千颗星，备受开发者关注")
        elif repo.stars >= 1000:
            parts.append("⭐ 这是一个受欢迎的项目，拥有超过1千颗星，值得关注")
        elif repo.stars >= 500:
            parts.append("⭐ 这是一个有潜力的项目，正在快速成长中")
        else:
            parts.append("⭐ 这是一个新兴项目，值得关注和支持")

        # 5. 推荐使用场景
        use_cases = self._suggest_use_cases(repo)
        if use_cases:
            parts.append(f"推荐场景：{use_cases}")

        # 6. 快速开始
        parts.append(f"🚀 快速开始：访问 {repo.url} 查看文档和下载")

        return "。".join(parts) + "。"

    def _suggest_use_cases(self, repo: RepoInfo) -> str:
        """
        根据项目信息推荐使用场景

        Args:
            repo: 仓库信息

        Returns:
            使用场景建议
        """
        use_cases = []

        # 根据标签判断使用场景
        topic_set = set(repo.topics)

        if "cli" in topic_set or "command-line" in topic_set:
            use_cases.append("命令行工具开发")
        if "api" in topic_set or "rest-api" in topic_set or "graphql" in topic_set:
            use_cases.append("API开发")
        if "web" in topic_set or "frontend" in topic_set or "react" in topic_set or "vue" in topic_set:
            use_cases.append("Web应用开发")
        if "mobile" in topic_set or "ios" in topic_set or "android" in topic_set or "flutter" in topic_set:
            use_cases.append("移动应用开发")
        if "ai" in topic_set or "machine-learning" in topic_set or "deep-learning" in topic_set or "llm" in topic_set:
            use_cases.append("AI/机器学习")
        if "data" in topic_set or "data-science" in topic_set or "visualization" in topic_set:
            use_cases.append("数据分析和可视化")
        if "devops" in topic_set or "docker" in topic_set or "kubernetes" in topic_set or "ci-cd" in topic_set:
            use_cases.append("DevOps和自动化")
        if "security" in topic_set or "authentication" in topic_set or "encryption" in topic_set:
            use_cases.append("安全开发")
        if "testing" in topic_set or "test" in topic_set:
            use_cases.append("软件测试")
        if "monitoring" in topic_set or "logging" in topic_set:
            use_cases.append("系统监控")
        if "database" in topic_set or "sql" in topic_set or "nosql" in topic_set:
            use_cases.append("数据库管理")
        if "automation" in topic_set:
            use_cases.append("自动化任务")
        if "scraping" in topic_set or "crawler" in topic_set:
            use_cases.append("网络爬虫")
        if "game" in topic_set or "game-engine" in topic_set:
            use_cases.append("游戏开发")
        if "iot" in topic_set or "embedded" in topic_set:
            use_cases.append("物联网和嵌入式开发")
        if "blockchain" in topic_set or "crypto" in topic_set:
            use_cases.append("区块链开发")

        if use_cases:
            return "、".join(use_cases[:3])  # 最多显示3个
        else:
            # 根据语言推荐
            lang_cases = {
                "Python": "数据科学、机器学习、Web开发",
                "JavaScript": "Web开发、Node.js后端",
                "TypeScript": "类型安全的Web开发",
                "Java": "企业级应用开发",
                "Go": "云原生开发、微服务",
                "Rust": "系统编程、WebAssembly",
                "C++": "高性能应用、游戏开发",
                "Swift": "iOS/macOS应用开发",
                "Kotlin": "Android应用开发",
                "Ruby": "Web应用开发",
                "PHP": "Web后端开发",
            }
            return lang_cases.get(repo.language, "软件开发")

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
            lines.append(f"   介绍: {repo['detailed_intro']}")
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
