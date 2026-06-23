# AI产业链 · 世界竞争格局全局分析

AI算力产业链竞争格局看板，涵盖 11 大环节 × 50+ 细分领域 × 90+ A股标的，支持四级下钻交互。

## 部署到 GitHub Pages 并启用自动更新

### 1. 初始化 Git 仓库

```bash
git init
git add .
git commit -m "init: AI产业链竞争格局全局分析"
```

### 2. 创建 GitHub 仓库

在 GitHub 上新建仓库（设为 Public），然后：

```bash
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git branch -M main
git push -u origin main
```

### 3. 启用 GitHub Pages

- 仓库 → Settings → Pages → Source: **GitHub Actions**
- 或选择 Deploy from a branch: `main` / `/(root)`

### 4. 激活自动更新 Workflow

- 仓库 → Actions → **Daily Stock Data Update**
- 首次手动点 **Run workflow** 测试
- 之后每天北京时间 15:30 自动更新 `data.json`

### 5. 本地测试数据抓取

```bash
pip install requests
python scripts/fetch_data.py
# 输出 data.json
```

## 数据更新机制

| 数据类型 | 更新方式 | 频率 |
|----------|----------|------|
| 股价/涨跌/PE/PB/市值 | 东财JSONP实时拉取 | 每60秒（交易时段） |
| 盘后快照 data.json | GitHub Actions + 腾讯财经API | 每日 15:30（收盘后） |
| 全球市占率份额 | 手动维护（跟随IDC/TrendForce报告） | 季度级 |
| 卡脖子等级/核心逻辑 | 手动维护 | 分析师判断 |

## 文件结构

```
.
├── index.html                  # 主页面（打开即用）
├── data.json                   # 每日自动更新（GitHub Actions生成）
├── scripts/
│   └── fetch_data.py           # Python数据抓取脚本
├── .github/workflows/
│   └── daily-update.yml        # GitHub Actions定时任务
└── README.md
```

## 免责声明

本页面仅供研究参考，不构成投资建议。数据来源为公开API，可能存在延迟或误差。
