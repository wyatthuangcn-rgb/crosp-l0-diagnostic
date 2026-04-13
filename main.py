"""Railway 入口 - 直接导入 backend app"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))
from app import app  # noqa: F401

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
