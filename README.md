# 热搜数据采集与AI分析系统

一个基于 Python 的自动化多平台热搜聚合与 AI 分析工具，能够从全球多个新闻平台采集热点新闻，并利用不同的 AI 模型进行摘要、分析和汇总。

## 项目简介

本项目旨在自动化获取全球热点新闻，通过 AI 模型生成每日/每小时的分析报告。系统支持从微博、抖音、Reddit、Twitter、Yahoo JP 等多个国内外平台采集热搜数据，并使用智谱 AI、Gemini、DeepSeek、Qwen 等多个 AI 模型进行智能分析和总结。

## 功能特性

- **多平台新闻采集**：支持 89 个国家/地区的 Twitter 热搜，以及微博、抖音、Reddit、Yahoo JP 等平台
- **AI 智能分析**：集成多个 AI 模型（智谱、Gemini、ModelScope、NVIDIA、自定义 API），自动选择响应最快的模型
- **智能搜索摘要**：使用 Tavily API 对热搜进行深度搜索和摘要，支持多 Key 自动轮换
- **双重数据存储**：同时支持 SQLite 数据库和 JSON 文件存储，数据保留最近 4 天
- **代理管理**：智能代理管理器，自动检测代理是否生效（通过对比出口 IP）
- **定时报告**：每小时生成热搜分析报告，18:00 后生成每日汇总报告
- **数据去重**：智能去重机制，避免重复数据存储

## 技术栈

- **Python 3.x**
- **网络请求**：Requests
- **HTML 解析**：BeautifulSoup4
- **AI 搜索**：Tavily
- **AI 模型**：智谱 AI、Google Gemini、ModelScope、NVIDIA NIM、自定义 OpenAI 格式 API
- **数据存储**：SQLite3
- **配置管理**：python-dotenv
- **日志记录**：logging

## 项目结构

```
新闻/
├── main.py                 # 主程序入口
├── requirements.txt        # 依赖包列表
├── .env example           # 配置文件模板
├── utils/
│   ├── __init__.py
│   ├── news.py            # 热搜数据采集模块
│   ├── aiSearch.py        # Tavily AI 搜索模块
│   ├── chatGpt.py         # AI 模型调用模块
│   ├── database.py        # SQLite 数据库操作
│   ├── Json.py            # JSON 文件存储
│   └── proxyManager.py    # 代理管理器
├── data/
│   ├── news.db            # SQLite 数据库
│   └── news.json          # JSON 数据文件
└── TavilyKey.txt          # Tavily API Key 文件（需自行创建）
```

## 安装步骤

### 1. 克隆或下载项目

```bash
cd 新闻
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

核心依赖包括：
- beautifulsoup4==4.14.3
- fake_useragent==2.2.0
- python-dotenv==1.2.2
- Requests==2.32.5
- tavily_python==0.7.22

### 3. 配置环境变量

复制 `.env example` 为 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置必要的参数：

#### 必填配置

```env
# 存储配置
saveAsDB=True
saveAsJson=True
DB_NAME=news.db
Json_NAME=news.json

# Tavily API Key（必需）
# 前往 https://app.tavily.com/ 申请
TavilyKeyFile=TavilyKey.txt
```

创建 `TavilyKey.txt` 文件，每行一个 API Key：

```
your_tavily_api_key_1
your_tavily_api_key_2
```

#### AI 模型配置（至少配置一个）

```env
# 智谱 AI（推荐国内使用）
# 前往 https://openai.zhipuai.cn/ 申请
ZhipuKey=your_zhipu_api_key
ZhipuModel=glm-4.5-flash

# Google Gemini
# 前往 https://ai.google.dev/ 申请
GeminiKey=your_gemini_api_key
GeminiModel=gemini-2.5-flash-lite

# ModelScope
# 前往 https://modelscope.cn/ 申请
ModelScopeKey=your_modelscope_api_key
ModelScopeModel=deepseek-ai/DeepSeek-V3.2

# NVIDIA NIM
# 前往 https://www.nvidia.cn/ 申请
NvidiaKey=your_nvidia_api_key
NvidiaModel=z-ai/glm4.7

# 自定义 API（兼容 OpenAI 格式）
CustomApiUrl=https://apis.iflow.cn/v1
CustomApiKey=your_custom_api_key
CustomApiModel=qwen3-vl-plus
```

#### 可选配置

```env
# Reddit Cookie（如需采集 Reddit）
RedditCookie=your_reddit_cookie

# 代理设置（可选）
proxyUrl=127.0.0.1:7890

# AI 分析规则（可选，使用默认值即可）
AiRulesEveryHours="你是一个热搜信息总结助手..."
AiRulesEveryDay="你是一个每日热搜分析师..."
```

## 运行方式

### 直接运行

```bash
python main.py
```

### 定时运行（推荐）

使用系统定时任务（如 Windows 任务计划程序、Linux cron）每小时运行一次。

**Linux/Mac cron 示例**：

```bash
# 每小时的第 0 分钟运行
0 * * * * cd /path/to/新闻 && python main.py
```

**Windows 任务计划程序**：
1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器为"每天"，重复间隔为"1小时"
4. 操作为"启动程序"，程序路径为 `python.exe`，参数为 `main.py` 的完整路径

## 核心流程

```
main.py
  └─ ai_report_hours()
       ├─ News.get_hot_search(country, platform)   # 抓取热搜
       │    └─ AiSearch.Tavily(title)              # 对前50%条目做 Tavily 搜索摘要
       ├─ ChatGpt.tellAI(platform, hotres)         # AI 总结全部热搜
       └─ save_hot_search / save_ai_report         # 双写 SQLite + JSON
  └─ ai_report_days()  (18:00 后触发)
       └─ ChatGpt.tellAI("每日总结", ...)           # 生成当日汇总报告
```

## 数据存储

### SQLite 数据库（data/news.db）

包含 4 张表：

- **hot_search**：原始热搜数据
  - id, location, platform, title, tavily, created_at

- **ai_reports**：每小时 AI 总结
  - id, location, platform, summary, report_type, created_at

- **today_reports**：每日 AI 总结
  - id, location, platform, summary, report_type, created_at

- **system_logs**：系统日志
  - id, message, created_at

### JSON 文件（data/news.json）

结构：

```json
{
  "hot_search": [],
  "ai_reports": [],
  "today_reports": [],
  "system_logs": []
}
```

### 数据保留策略

- 初始化时自动清理 4 天前的数据
- 时间戳使用 UTC+8（北京时间）

## 支持的平台

| 国家 | 平台 | 数据源 |
|------|------|--------|
| 中国 | 微博 | uapis.cn API |
| 中国 | 抖音 | uapis.cn API |
| 美国 | Reddit | Reddit JSON API |
| 日本 | Yahoo JP | __NEXT_DATA__ 解析 |
| 全球 | Twitter | getdaytrends.com |
| 其他 88 个国家/地区 | Twitter | getdaytrends.com |

## 开发指南

### 添加新平台支持

1. 在 `main.py` 的 `tasks` 列表中添加配置：

```python
tasks = [
    {"country": "国家名", "platform": "平台名"},
    # ...
]
```

2. 在 `utils/news.py` 的 `News.platform_mapping` 中添加映射：

```python
platform_mapping = {
    ('国家名', '平台名'): '方法名',
    # ...
}
```

3. 在 `News` 类中实现对应方法：

```python
def 方法名(self):
    # 返回格式：[{"title": "...", "Tavily_result": "..."}, ...]
    pass
```

4. 在 `ChatGpt._format_hot_item()` 中添加格式化逻辑（如果需要特殊格式）

### 代码规范

- 遵循 Clean Code 原则
- 保持 DRY（Don't Repeat Yourself）和 KISS（Keep It Simple, Stupid）
- 使用具有明确业务意图的变量名和函数名
- 模块化设计，单一职责

### 关键设计约定

- **AI 模型调用**：`testAI()` 必须在 `tellAI()` 前调用，否则 `self.choice` 为空导致无输出
- **代理管理**：`ProxyManager` 是单例，全局共享同一代理状态
- **数据去重**：`hot_search` 按 `(location, platform, title)` 去重；`ai_reports` 按 `(location, platform, report_type="%Y-%m-%d %H")` 去重
- **Tavily 搜索**：只处理前 50% 条目，节省 API 配额

## 常见问题

### AI 模型无输出

**原因**：未在 `tellAI()` 前调用 `testAI()`

**解决方法**：
- 确保在 `main.py` 中初始化顺序正确：
  ```python
  ai = ChatGpt()
  ai.testAI()  # 必须在 tellAI() 前调用
  ```
- 检查 `.env` 中至少配置了一个可用的 AI 模型 Key

### 代理不生效

**原因**：代理通过对比出口 IP 判断是否生效，而非仅测试连通性

**解决方法**：
- 确保代理地址正确（如 `127.0.0.1:7890`）
- 如果出口 IP 未改变，系统会自动禁用代理并使用直连
- 智谱和 ModelScope 强制直连（`use_proxy=False`），Gemini 走代理（`use_proxy=True`）

### Tavily 配额耗尽

**原因**：单个 API Key 的配额已用完

**解决方法**：
- 在 `TavilyKey.txt` 中添加多个 Key（每行一个）
- 系统会自动轮换 Key，检测到配额错误时自动切换

### 数据库锁定

**原因**：多进程同时写入同一数据库

**解决方法**：
- SQLite 连接已设置 15 秒超时（`timeout=15`）
- 避免多进程同时运行
- 使用定时任务时确保上一次运行已完成

### Reddit 抓取失败

**原因**：未配置 Reddit Cookie 或 Cookie 已过期

**解决方法**：
- 登录 Reddit，获取 Cookie
- 在 `.env` 中配置 `RedditCookie`

## 许可证

本项目仅供学习和研究使用。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请通过 Issue 联系。
