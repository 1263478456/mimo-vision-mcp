---
identifier: mimo-vision
name: MiMo Vision
description: 使用小米 MiMo V2.5 Vision API 分析图片，让纯文本模型也能看图
version: 2.0.0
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

> 调用 MiMo V2.5 Vision API 分析图片

## 何时使用

用户要求识别/分析图片、截图、错误信息、UI 设计稿时。

## 执行方式

使用 `execScript` 运行内联 Python，无需外部文件依赖。

**标准识别**：

```bash
python -c "
import sys, os, base64, httpx
img = r'<图片路径>'
if not os.path.exists(img):
    print(f'File not found: {img}')
    sys.exit(1)
with open(img, 'rb') as f:
    b64 = base64.b64encode(f.read()).decode()
suffix = img.rsplit('.', 1)[-1].lower()
mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg',
        'gif': 'image/gif', 'webp': 'image/webp', 'bmp': 'image/bmp'}.get(suffix, 'image/png')
resp = httpx.post(
    'https://token-plan-cn.xiaomimimo.com/v1/chat/completions',
    headers={'Authorization': f\"Bearer {os.environ['MIMO_API_KEY']}\", 'Content-Type': 'application/json'},
    json={'model': 'mimo-v2.5', 'messages': [{'role': 'user', 'content': [
        {'type': 'text', 'text': '请详细描述这张图片的内容，包括所有可见的文字、UI元素、布局和颜色。'},
        {'type': 'image_url', 'image_url': {'url': f'data:{mime};base64,{b64}'}}
    ]}], 'temperature': 0.3, 'max_tokens': 4096},
    timeout=60.0)
resp.raise_for_status()
print(resp.json()['choices'][0]['message']['content'])
"
```

**自定义提示词**：将 `<图片路径>` 替换为实际路径，并修改 `text` 中的提示词。

## 前置条件

- Python 3.9+ / `pip install httpx`
- 环境变量 `MIMO_API_KEY`（存储在 LobeHub 凭据中）
