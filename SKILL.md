---
identifier: mimo-vision
name: MiMo Vision
description: 使用小米 MiMo V2.5 Vision API 分析图片
version: 2.1.0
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

# MiMo Vision

> 调用 MiMo V2.5 Vision API 分析图片。支持三种输入：本地路径 / URL / base64。

## 何时使用

用户要求识别/分析图片时。优先尝试：URL > 本地路径 > base64。

## 执行步骤

### 1. 获取图片源

- 如果用户提供了 LobeHub 消息中的图片，尝试获取其 URL
- 如果用户提供了本地文件路径，直接使用
- 如果图片无法以 URL 形式获取，用 base64

### 2. 调用 API

```bash
python -c "
import sys, os, base64, httpx

# 图片源（由 Agent 填入实际值）
img_source = '<URL或base64>'
prompt = '请详细描述这张图片的内容，包括所有可见的文字、UI元素、布局和颜色。'

# 处理 URL：直接传给 API
# 处理 base64：保持 data:image/xxx;base64,... 格式
# API 统一接收 image_url 格式

resp = httpx.post(
    'https://token-plan-cn.xiaomimimo.com/v1/chat/completions',
    headers={'Authorization': f\"Bearer {os.environ['MIMO_API_KEY']}\", 'Content-Type': 'application/json'},
    json={'model': 'mimo-v2.5', 'messages': [{'role': 'user', 'content': [
        {'type': 'text', 'text': prompt},
        {'type': 'image_url', 'image_url': {'url': img_source}}
    ]}], 'temperature': 0.3, 'max_tokens': 4096},
    timeout=60.0)
resp.raise_for_status()
print(resp.json()['choices'][0]['message']['content'])
"
```

### 3. 如果图片是本地文件

先用 base64 编码再传给 API：

```python
import base64
with open(r'<path>', 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
img_source = f'data:image/png;base64,{b64}'
```

## 前置条件

- `pip install httpx`
- `MIMO_API_KEY` 环境变量（从凭据系统注入）
