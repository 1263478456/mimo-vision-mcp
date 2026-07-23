---
identifier: mimo-vision
name: MiMo Vision
description: 使用小米 MiMo V2.5 Vision API 分析图片，让纯文本模型也能看图
version: 1.1.2
author: lyb69177116
license: MIT
repository: https://github.com/1263478456/mimo-vision
tags:
  - vision
  - image
  - mimo
  - ocr
  - xiaomi
---

# MiMo Vision - 图片识别 Skill

> 使用小米 MiMo V2.5 Vision API 分析图片，让纯文本模型也能看图

## 何时激活

当用户要求以下操作时激活此 Skill：
- 识别/分析/描述图片、截图
- 提取图片中的文字（OCR）
- 分析错误截图
- 分析 UI 设计稿

## 使用方法

**标准识别**（自动获取详细描述）：

```bash
python run.py <图片路径>
```

**自定义提示词**：

```bash
python run.py <图片路径> "<自定义提示词>"
```

## 执行流程

1. 用户提供图片路径
2. 将图片路径写入 `_img_path.txt`（UTF-8 编码，避免 Windows 中文路径乱码）
3. 执行 `python run.py`
4. 返回 MiMo V2.5 的分析结果

## 前置条件

- Python 3.9+
- `pip install httpx`
- 环境变量 `MIMO_API_KEY`（小米 MiMo API 密钥）
- 环境变量 `MIMO_BASE_URL`（默认 `https://token-plan-cn.xiaomimimo.com/v1`）

## 项目文件

| 文件 | 说明 |
|------|------|
| `run.py` | 入口脚本，处理路径编码 |
| `vision_analyze.py` | 核心：调用 MiMo V2.5 Vision API |
| `requirements.txt` | Python 依赖 |
| `SKILL.md` | 本文件 |

## 常见场景提示词示例

| 场景 | 提示词 |
|------|--------|
| 错误截图分析 | `请分析这个错误截图，提取错误信息、错误码、堆栈，并给出修复建议` |
| UI 还原 | `请根据这个 UI 截图，生成 React + Tailwind CSS 代码` |
| OCR 提取 | `请精确提取图片中的所有文字，保持原始格式` |
| 图表提取 | `请提取这个图表的所有数据，用表格形式输出` |
