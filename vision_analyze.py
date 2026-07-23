import base64, httpx, sys, os

# Load .env if exists
env_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(env_file):
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() not in os.environ:
                    os.environ[k.strip()] = v.strip()

API_KEY = os.environ.get("MIMO_API_KEY", "")
BASE_URL = os.environ.get("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1")

def analyze(image_path: str, prompt: str = None) -> str:
    if not os.path.exists(image_path):
        return f"Error: File not found: {image_path}"
    
    if prompt is None:
        prompt = "请详细描述这张图片的内容，包括所有可见的文字、UI元素、布局和颜色。"
    
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    
    suffix = image_path.rsplit(".", 1)[-1].lower()
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", 
            "gif": "image/gif", "webp": "image/webp", "bmp": "image/bmp"}.get(suffix, "image/png")
    
    resp = httpx.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={
            "model": "mimo-v2.5",
            "messages": [{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
            ]}],
            "temperature": 0.3,
            "max_tokens": 4096,
        },
        timeout=60.0,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

if __name__ == "__main__":
    import io
    # Force UTF-8 output on Windows
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    
    # Read path from file to avoid cmd.exe encoding issues
    path_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_img_path.txt")
    if os.path.exists(path_file):
        with open(path_file, encoding="utf-8") as f:
            image_path = f.read().strip()
    elif len(sys.argv) >= 2:
        image_path = sys.argv[1]
    else:
        print("Usage: python vision_analyze.py <image_path> [prompt]")
        print("  or write path to _img_path.txt and run without args")
        sys.exit(1)
    
    prompt = sys.argv[2] if len(sys.argv) > 2 else None
    
    result = analyze(image_path, prompt)
    print(result)
