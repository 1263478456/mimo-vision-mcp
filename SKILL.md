# MiMo Vision MCP

> 让 MiMo V2.5 Pro（纯文本模型）拥有图片识别能力

[![GitHub stars](https://img.shields.io/github/stars/lyb69177116/mimo-vision-mcp)](https://github.com/lyb69177116/mimo-vision-mcp)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 这是什么？

MiMo V2.5 Pro 编程能力强但不支持图片输入。MiMo V2.5 支持图片（Vision）但编程能力弱于 Pro。

这个 MCP Server 作为桥梁：**你继续用 Pro 编程 → 遇到图片自动切换 V2.5 识别 → 结果返回 Pro 继续处理**，全程无感。

## 工作流程

```
你用 MiMo V2.5 Pro 编程
    ↓
遇到图片（截图/错误/设计稿）
    ↓
MCP 自动调用 MiMo V2.5 Vision API
    ↓
返回图片分析结果（文字描述）
    ↓
Pro 继续处理编程任务
```

## 提供的工具

| 工具名 | 功能 | 适用场景 |
|--------|------|----------|
| `describe_image` | 识别/描述图片 | 截图分析、UI 描述 |
| `extract_text_from_image` | OCR 文字提取 | 代码截图、错误日志 |
| `analyze_error_screenshot` | 错误截图分析 | 自动提取堆栈、分析和修复建议 |
| `analyze_ui_design` | UI 设计稿分析 | 前端还原代码、设计评审 |
| `compare_images` | 对比两张图片 | UI 还原对比、效果对比 |

## 快速开始

### 1. 获取 API Key

访问 [小米 MiMo 开放平台](https://platform.xiaomimimo.com) 获取 API Key。

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 设置环境变量

```bash
# Windows
set MIMO_API_KEY=你的API密钥

# Linux/Mac
export MIMO_API_KEY=你的API密钥
```

### 4. 配置 MCP

#### Claude Code

编辑 `~/.claude/.mcp.json`：

```json
{
  "mcpServers": {
    "mimo-vision": {
      "command": "python",
      "args": ["D:/path/to/mimo-vision-mcp/server.py"],
      "env": {
        "MIMO_API_KEY": "你的API密钥"
      }
    }
  }
}
```

#### LobeHub

在 LobeHub 的「自定义 MCP 技能」页面添加：

- **命令**：`python`
- **参数**：指向 `server.py` 的完整路径
- **环境变量**：`MIMO_API_KEY=你的API密钥`

### 5. 使用

在编程对话中直接发送图片即可，MCP 会自动识别分析。

## 支持模型

默认使用 `mimo-v2.5`，也支持以下模型：

| 环境变量 | 说明 | 默认值 |
|----------|------|--------|
| `MIMO_API_KEY` | API 密钥（必填） | - |
| `MIMO_BASE_URL` | API 端点 | `https://token-plan-cn.xiaomimimo.com/v1` |
| `VISION_MODEL` | 视觉模型 | `mimo-v2.5` |

## 项目结构

```
mimo-vision-mcp/
├── server.py           # MCP Server 主程序
├── vision_analyze.py   # 图片识别核心逻辑
├── run.py              # 一键识别脚本
├── start.bat           # Windows 启动脚本
├── install.bat         # 一键安装脚本
├── requirements.txt    # Python 依赖
├── .env.example        # 环境变量模板
├── SKILL.md            # 本文件
└── README.md           # 详细文档
```

## License

MIT
