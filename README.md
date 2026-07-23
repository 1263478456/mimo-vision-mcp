# MiMo Vision MCP Server

为纯文本模型（如 MiMo V2.5 Pro、DeepSeek 等）提供图片识别能力。

## 工作原理

```
用户发送图片 → 主模型调用 MCP tool → MCP 调用 MiMo V2.5 Vision API → 返回分析结果 → 主模型继续处理
```

## 提供的工具

| 工具名 | 功能 | 适用场景 |
|--------|------|----------|
| `describe_image` | 识别/描述图片 | 截图分析、UI 描述、通用图片理解 |
| `extract_text_from_image` | 提取图片文字 | OCR、代码截图、错误日志 |
| `analyze_error_screenshot` | 分析错误截图 | 自动提取错误堆栈、分析原因、给出修复建议 |
| `analyze_ui_design` | 分析 UI 设计稿 | 前端还原、设计评审、组件分析 |
| `compare_images` | 对比两张图片 | UI 还原对比、前后效果对比 |

## 快速安装

### 方法一：自动安装（推荐）

1. 双击运行 `install.bat`
2. 输入你的 MiMo API Key
3. 完成

### 方法二：手动安装

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 设置环境变量
set MIMO_API_KEY=your_api_key    # Windows
export MIMO_API_KEY=your_api_key # Linux/Mac

# 3. 测试运行
python server.py
```

## 配置到 Claude Code

编辑 `~/.claude/.mcp.json`，添加：

```json
{
  "mcpServers": {
    "mimo-vision": {
      "command": "python",
      "args": ["D:/lobework/mimo-vision-mcp/server.py"],
      "env": {
        "MIMO_API_KEY": "你的API密钥"
      }
    }
  }
}
```

## 配置到其他 MCP 客户端

任何支持 MCP 协议的客户端都可以使用：

```bash
# 通用启动命令
MIMO_API_KEY=your_key python server.py
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `MIMO_API_KEY` | MiMo API 密钥（必须） | - |
| `MIMO_BASE_URL` | API 端点 | `https://api.xiaomimimo.com/v1` |
| `VISION_MODEL` | 视觉模型名称 | `mimo-v2.5` |

## API Key 获取

1. 访问 https://platform.xiaomimimo.com
2. 注册/登录
3. 进入「API 密钥」页面创建密钥

## 支持的图片格式

PNG, JPEG, GIF, WebP, BMP

## License

MIT
