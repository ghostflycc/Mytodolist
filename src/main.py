"""
MyTodolist 应用入口

个人任务管理应用，支持日/周/月视图、周期任务等功能。
"""

import sys
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 将 src 作为包使用
sys.path.insert(0, str(project_root.parent))

from src.config import Config
from src.data import DataManager
from src.ui import MainWindow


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
            # 首次运行，数据文件可能不存在

        # 创建并显示主窗口
        app = MainWindow(data_manager, config)
        app.mainloop()

    except Exception as e:
        messagebox.showerror("启动失败", f"应用启动失败：\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
