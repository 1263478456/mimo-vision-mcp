"""
MiMo Vision MCP Server
======================
让 MiMo V2.5 Pro（纯文本）通过 MCP 调用 MiMo V2.5（视觉模型）处理图片。

工作流程：
  用户发送图片 → 主模型调用 MCP tool → MCP 调用 MiMo V2.5 API → 返回图片描述 → 主模型继续处理

使用方式：
  1. 安装依赖：pip install -r requirements.txt
  2. 设置环境变量：MIMO_API_KEY
  3. 启动：python server.py
"""

import os
import sys
import json
import base64
import logging
from pathlib import Path
from typing import Optional

import httpx
from mcp.server.fastmcp import FastMCP

# ── 配置 ──────────────────────────────────────────────────────────────────────
MIMO_API_KEY = os.environ.get("MIMO_API_KEY", "")
MIMO_BASE_URL = os.environ.get("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")
VISION_MODEL = os.environ.get("VISION_MODEL", "mimo-v2.5")

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("mimo-vision-mcp")

# ── MCP Server ────────────────────────────────────────────────────────────────
mcp = FastMCP(
    "mimo-vision",
    instructions="MiMo V2.5 视觉 MCP —— 为纯文本模型提供图片识别能力。使用 describe_image 工具发送图片给 MiMo V2.5 进行分析。",
)

# ── 辅助函数 ──────────────────────────────────────────────────────────────────
SUPPORTED_FORMATS = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
    ".bmp": "image/bmp",
}


def _resolve_image_source(image_path: Optional[str] = None, image_url: Optional[str] = None, image_base64: Optional[str] = None) -> str:
    """将图片源转换为 OpenAI vision API 兼容的 image_url 格式。"""
    if image_url:
        return image_url
    if image_base64:
        # 如果已经是 data URI 格式，直接返回
        if image_base64.startswith("data:"):
            return image_base64
        return f"data:image/png;base64,{image_base64}"
    if image_path:
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"图片文件不存在: {image_path}")
        suffix = path.suffix.lower()
        mime = SUPPORTED_FORMATS.get(suffix)
        if not mime:
            raise ValueError(f"不支持的图片格式: {suffix}，支持: {', '.join(SUPPORTED_FORMATS.keys())}")
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f"data:{mime};base64,{data}"
    raise ValueError("请提供 image_path、image_url 或 image_base64 中的任意一个")


async def _call_mimo_vision(messages: list, temperature: float = 0.3) -> str:
    """调用 MiMo V2.5 Vision API。"""
    if not MIMO_API_KEY:
        raise RuntimeError("MIMO_API_KEY 环境变量未设置，请先配置 API Key")

    headers = {
        "Authorization": f"Bearer {MIMO_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": VISION_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 4096,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{MIMO_BASE_URL}/chat/completions",
            headers=headers,
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    logger.info(f"Vision API 调用完成 | tokens: {usage.get('total_tokens', '?')}")
    return content


# ── Tools ─────────────────────────────────────────────────────────────────────

@mcp.tool()
async def describe_image(
    image_path: str = "",
    image_url: str = "",
    prompt: str = "请详细描述这张图片的内容，包括所有可见的文字、UI元素、布局和颜色。如果是截图或错误信息，请完整转录所有文字。",
) -> str:
    """
    识别/描述单张图片。适用于：截图分析、UI 描述、错误信息识别、设计稿理解等。
    
    参数：
        image_path: 本地图片文件路径（如 C:/Users/xxx/screenshot.png）
        image_url: 图片的网络 URL
        prompt: 自定义提示词（可选，默认会详细描述图片内容）
    
    注意：image_path、image_url 二选一。
    """
    try:
        image_content = _resolve_image_source(image_path=image_path or None, image_url=image_url or None)
    except (FileNotFoundError, ValueError) as e:
        return f"❌ 错误: {e}"

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_content}},
            ],
        }
    ]

    try:
        result = await _call_mimo_vision(messages)
        return f"🖼️ 图片识别结果：\n\n{result}"
    except httpx.HTTPStatusError as e:
        return f"❌ API 请求失败 (HTTP {e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"❌ 图片识别失败: {e}"


@mcp.tool()
async def extract_text_from_image(
    image_path: str = "",
    image_url: str = "",
    language: str = "自动检测",
) -> str:
    """
    从图片中提取/OCR 所有文字内容。适用于：截图中的代码、错误日志、文档扫描等。
    
    参数：
        image_path: 本地图片文件路径
        image_url: 图片的网络 URL
        language: 文字语言（如 "中文"、"英文"、"自动检测"）
    
    注意：image_path、image_url 二选一。
    """
    try:
        image_content = _resolve_image_source(image_path=image_path or None, image_url=image_url or None)
    except (FileNotFoundError, ValueError) as e:
        return f"❌ 错误: {e}"

    prompt = f"请精确提取图片中的所有文字内容。语言：{language}。要求：1) 保持原始格式和换行；2) 不要添加任何解释或描述；3) 如果有代码，保持代码格式；4) 如果有表格，用 Markdown 表格格式输出。"

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_content}},
            ],
        }
    ]

    try:
        result = await _call_mimo_vision(messages)
        return f"📝 文字提取结果：\n\n{result}"
    except httpx.HTTPStatusError as e:
        return f"❌ API 请求失败 (HTTP {e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"❌ 文字提取失败: {e}"


@mcp.tool()
async def analyze_error_screenshot(
    image_path: str = "",
    image_url: str = "",
) -> str:
    """
    专门分析错误截图/报错信息。自动提取错误堆栈、错误码、上下文代码等。
    
    参数：
        image_path: 本地错误截图路径
        image_url: 错误截图的网络 URL
    
    注意：image_path、image_url 二选一。
    """
    try:
        image_content = _resolve_image_source(image_path=image_path or None, image_url=image_url or None)
    except (FileNotFoundError, ValueError) as e:
        return f"❌ 错误: {e}"

    prompt = """请分析这张错误截图/报错信息，按以下结构输出：

## 错误概述
简要说明发生了什么错误

## 完整错误信息
逐字转录所有错误文字（保持原始格式）

## 错误原因分析
分析可能导致此错误的原因

## 解决建议
给出具体的修复方案和步骤"""

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_content}},
            ],
        }
    ]

    try:
        result = await _call_mimo_vision(messages)
        return f"🔍 错误分析结果：\n\n{result}"
    except httpx.HTTPStatusError as e:
        return f"❌ API 请求失败 (HTTP {e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"❌ 错误分析失败: {e}"


@mcp.tool()
async def analyze_ui_design(
    image_path: str = "",
    image_url: str = "",
    task: str = "描述",
) -> str:
    """
    分析 UI 设计稿/界面截图。适用于：前端开发还原 UI、设计评审、组件分析等。
    
    参数：
        image_path: 本地 UI 截图/设计稿路径
        image_url: UI 截图的网络 URL
        task: 分析任务类型（"描述"、"还原代码"、"组件分析"、"对比差异"）
    
    注意：image_path、image_url 二选一。
    """
    try:
        image_content = _resolve_image_source(image_path=image_path or None, image_url=image_url or None)
    except (FileNotFoundError, ValueError) as e:
        return f"❌ 错误: {e}"

    prompts = {
        "描述": "请详细描述这个 UI 界面的布局、组件、颜色、字体和交互元素。",
        "还原代码": "请根据这个 UI 截图，生成对应的 React + Tailwind CSS 代码。要求：1) 还原布局和样式；2) 使用语义化组件；3) 适配响应式。",
        "组件分析": "请分析这个 UI 中使用了哪些组件、设计模式和布局技巧。",
        "对比差异": "请详细对比两张图片的差异，列出所有不同之处。",
    }
    prompt = prompts.get(task, prompts["描述"])

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_content}},
            ],
        }
    ]

    try:
        result = await _call_mimo_vision(messages)
        return f"🎨 UI 分析结果：\n\n{result}"
    except httpx.HTTPStatusError as e:
        return f"❌ API 请求失败 (HTTP {e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"❌ UI 分析失败: {e}"


@mcp.tool()
async def compare_images(
    image1_path: str = "",
    image1_url: str = "",
    image2_path: str = "",
    image2_url: str = "",
    prompt: str = "请对比这两张图片，详细描述它们的相同点和不同点。",
) -> str:
    """
    对比两张图片。适用于：UI 还原对比、前后效果对比、bug 复现截图对比等。
    
    参数：
        image1_path: 第一张图片路径
        image1_url: 第一张图片 URL
        image2_path: 第二张图片路径
        image2_url: 第二张图片 URL
        prompt: 自定义对比提示词
    
    注意：每张图片的 path/url 二选一。
    """
    try:
        img1 = _resolve_image_source(image_path=image1_path or None, image_url=image1_url or None)
        img2 = _resolve_image_source(image_path=image2_path or None, image_url=image2_url or None)
    except (FileNotFoundError, ValueError) as e:
        return f"❌ 错误: {e}"

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": f"这是第一张图片。"},
                {"type": "image_url", "image_url": {"url": img1}},
                {"type": "text", "text": f"这是第二张图片。"},
                {"type": "image_url", "image_url": {"url": img2}},
                {"type": "text", "text": prompt},
            ],
        }
    ]

    try:
        result = await _call_mimo_vision(messages)
        return f"🔄 图片对比结果：\n\n{result}"
    except httpx.HTTPStatusError as e:
        return f"❌ API 请求失败 (HTTP {e.response.status_code}): {e.response.text}"
    except Exception as e:
        return f"❌ 图片对比失败: {e}"


# ── Resources ─────────────────────────────────────────────────────────────────

@mcp.resource("config://mimo-vision")
def get_config() -> str:
    """返回当前 MCP 服务器配置信息。"""
    return json.dumps({
        "name": "mimo-vision",
        "version": "1.0.0",
        "vision_model": VISION_MODEL,
        "base_url": MIMO_BASE_URL,
        "api_key_set": bool(MIMO_API_KEY),
        "supported_formats": list(SUPPORTED_FORMATS.keys()),
    }, ensure_ascii=False, indent=2)


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not MIMO_API_KEY:
        logger.warning("MIMO_API_KEY not set! Please set via environment variable.")
        logger.info("  Windows: set MIMO_API_KEY=your_key")
        logger.info("  Linux/Mac: export MIMO_API_KEY=your_key")

    logger.info("MiMo Vision MCP Server starting...")
    logger.info(f"  Model: {VISION_MODEL}")
    logger.info(f"  API: {MIMO_BASE_URL}")
    logger.info(f"  Tools: describe_image, extract_text_from_image, analyze_error_screenshot, analyze_ui_design, compare_images")

    # 支持通过命令行参数选择传输模式
    # python server.py          -> stdio (默认, 用于 Claude Code 等)
    # python server.py --sse    -> SSE (用于 LobeHub 等 Web 客户端)
    transport = "stdio"
    if len(sys.argv) > 1 and sys.argv[1] == "--sse":
        transport = "sse"
        logger.info(f"  Transport: SSE (http://127.0.0.1:{mcp.settings.port})")
    else:
        logger.info("  Transport: stdio")

    mcp.run(transport=transport)
