"""
MiMo Vision - 一键图片识别
用法: python run.py
读取 _img_path.txt 中的路径进行识别
"""
import os, sys, subprocess, io

# Force UTF-8 output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

script_dir = os.path.dirname(os.path.abspath(__file__))
path_file = os.path.join(script_dir, "_img_path.txt")

if not os.path.exists(path_file):
    print("Error: _img_path.txt not found. Write the image path to this file first.")
    sys.exit(1)

with open(path_file, encoding="utf-8") as f:
    image_path = f.read().strip()

if not os.path.exists(image_path):
    print(f"Error: File not found: {image_path}")
    sys.exit(1)

# Run the analyze script
cmd = [sys.executable, os.path.join(script_dir, "vision_analyze.py")]
result = subprocess.run(cmd, capture_output=True)

stdout = result.stdout.decode("utf-8", errors="replace")
stderr = result.stderr.decode("utf-8", errors="replace")

print(stdout)
if stderr.strip():
    print(stderr, file=sys.stderr)

# Cleanup
os.remove(path_file)
