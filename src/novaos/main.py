"""兼容 scaffold 生成入口：转发到统一 CLI。"""

from novaos.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
