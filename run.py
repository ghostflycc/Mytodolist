"""
MyTodolist 启动脚本
"""
import sys
import os

# 将 src 目录设置为包的根目录
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, "src")
sys.path.insert(0, src_dir)

# 现在可以直接导入，无需 src. 前缀
from config import Config
from data import DataManager
from ui import MainWindow

import tkinter as tk
from tkinter import messagebox

def check_dependencies():
    """检查依赖"""
    missing = []

    try:
        import yaml
    except ImportError:
        missing.append("PyYAML")

    if missing:
        messagebox.showerror(
            "缺少依赖",
            f"请先安装以下依赖包：\n\n" + "\n".join(f"  - {pkg}" for pkg in missing) +
            "\n\n运行: pip install " + " ".join(missing)
        )
        return False

    return True

def main():
    """主函数"""
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)

    try:
        # 加载配置
        config = Config.load()

        # 创建数据管理器
        data_manager = DataManager(config)

        # 加载数据
        try:
            data_manager.load()
        except Exception as e:
            print(f"加载数据时出错: {e}")

        # 创建并显示主窗口
        app = MainWindow(data_manager, config)
        app.mainloop()

    except Exception as e:
        messagebox.showerror("启动失败", f"应用启动失败：\n{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
