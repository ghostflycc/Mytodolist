"""
主窗口
"""
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from datetime import date
from pathlib import Path
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
from src.data import DataManager
from src.services import TaskService, RecurringService, BackupService
from src.config import Config, VIEW_DAILY, VIEW_WEEKLY, VIEW_MONTHLY, VIEW_LIST
from src.ui.sidebar import Sidebar
from src.ui.views import DailyView, WeeklyView, MonthlyView, ListView
from src.ui.components import TaskDialog


def get_resource_path(relative_path: Path) -> Path:
    """获取资源文件路径，兼容打包后的应用"""
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后的临时目录
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent.parent.parent / relative_path


class MainWindow(tk.Tk):
    """主窗口"""

    def __init__(self, data_manager: DataManager, config: Config):
        """
        初始化主窗口

        Args:
            data_manager: 数据管理器
            config: 配置对象
        """
        super().__init__()

        self.data_manager = data_manager
        self.app_config = config
        self.task_service = TaskService(data_manager)
        self.recurring_service = RecurringService(data_manager)
        self.backup_service = BackupService(data_manager, config)

        self.current_view_name = VIEW_DAILY
        self.current_view: Optional[ttk.Frame] = None

        self.setup_window()
        self.setup_ui()
        self.setup_menu()

        # 注册数据监听器
        self.data_manager.add_listener(self._on_data_changed)

        # 设置窗口位置
        if self.app_config.window.x is not None and self.app_config.window.y is not None:
            self.geometry(self.app_config.window.get_geometry())
        else:
            self.center_window()

        # 注册关闭事件
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_window(self):
        """设置窗口"""
        self.title(f"{self.app_config.name} v{self.app_config.version}")
        self.geometry(f"{self.app_config.window.width}x{self.app_config.window.height}")
        self.minsize(900, 600)

        # 设置主题
        if self.app_config.display.theme == "dark":
            self.set_dark_theme()
        else:
            self.set_light_theme()

    def setup_ui(self):
        """设置 UI"""
        # 设置背景图片
        self.set_background_image()

        # 主容器
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True)

        # 侧边栏
        self.sidebar = Sidebar(
            main_container,
            on_view_change=self._on_view_change
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        # 视图容器
        self.view_container = ttk.Frame(main_container)
        self.view_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 创建视图
        self.views = {
            VIEW_DAILY: DailyView(self.view_container, self.data_manager),
            VIEW_WEEKLY: WeeklyView(self.view_container, self.data_manager),
            VIEW_MONTHLY: MonthlyView(self.view_container, self.data_manager),
            VIEW_LIST: ListView(self.view_container, self.data_manager)
        }

        # 设置回调
        for view in self.views.values():
            view.set_callbacks(
                on_edit=self._on_task_edit,
                on_complete=self._on_task_complete,
                on_delete=self._on_task_delete
            )

        # 设置侧边栏回调
        self.sidebar.set_add_task_callback(self._on_add_task)
        self.sidebar._on_filter_change = self._on_filter_change

        # 显示默认视图
        self.show_view(self.current_view_name)

        # 处理周期任务
        self.recurring_service.process_recurring_tasks()

        # 更新统计
        self._update_stats()

    def setup_menu(self):
        """设置菜单"""
        menubar = tk.Menu(self)

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="新建任务", command=self._on_add_task, accelerator="Ctrl+N")
        file_menu.add_separator()
        file_menu.add_command(label="数据备份", command=self._on_backup)
        file_menu.add_command(label="数据导出", command=self._on_export)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_close, accelerator="Ctrl+Q")
        menubar.add_cascade(label="文件", menu=file_menu)

        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="标签管理", command=self._on_manage_tags)
        edit_menu.add_command(label="项目管理", command=self._on_manage_projects)
        menubar.add_cascade(label="编辑", menu=edit_menu)

        # 视图菜单
        view_menu = tk.Menu(menubar, tearoff=0)
        view_menu.add_command(label="日视图", command=lambda: self.show_view(VIEW_DAILY))
        view_menu.add_command(label="周视图", command=lambda: self.show_view(VIEW_WEEKLY))
        view_menu.add_command(label="月视图", command=lambda: self.show_view(VIEW_MONTHLY))
        view_menu.add_command(label="列表视图", command=lambda: self.show_view(VIEW_LIST))
        menubar.add_cascade(label="视图", menu=view_menu)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="关于", command=self._on_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.config(menu=menubar)

        # 绑定快捷键
        self.bind("<Control-n>", lambda e: self._on_add_task())
        self.bind("<Control-q>", lambda e: self.on_close())

    def set_background_image(self):
        """设置背景图片"""
        if not HAS_PIL:
            return

        background_path = get_resource_path(Path("assets") / "background.jpg")
        if background_path.exists():
            try:
                image = Image.open(background_path)
                # 添加透明度效果
                image = image.convert("RGBA")
                alpha = image.split()[3]
                alpha = alpha.point(lambda p: p * 0.7)  # 70% 透明度
                image.putalpha(alpha)

                image = image.resize((1920, 1080), Image.Resampling.LANCZOS)
                self.bg_image = ImageTk.PhotoImage(image)
                self.bg_label = tk.Label(self, image=self.bg_image)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                self.bg_label.lower()  # 放到最底层
            except Exception as e:
                print(f"加载背景图片失败: {e}")

    def set_light_theme(self):
        """设置浅色主题"""
        style = ttk.Style()
        style.theme_use("clam")

        # 颜色定义 - 使用半透明效果
        bg_color = "#f0f5f9"  # 浅蓝灰色，半透明感
        fg_color = "#000000"
        accent_color = "#007ACC"

        style.configure(".", background=bg_color, foreground=fg_color)
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, foreground=fg_color)
        style.configure("TButton", background=accent_color, foreground="white")
        style.configure("TLabelframe", background=bg_color, foreground=fg_color)
        style.configure("TLabelframe.Label", background=bg_color, foreground=fg_color)

    def set_dark_theme(self):
        """设置深色主题"""
        style = ttk.Style()
        style.theme_use("clam")

        # 颜色定义
        bg_color = "#2d2d2d"
        fg_color = "#ffffff"
        accent_color = "#4a9eff"

        style.configure(".", background=bg_color, foreground=fg_color)
        style.configure("TFrame", background=bg_color)
        style.configure("TLabel", background=bg_color, foreground=fg_color)
        style.configure("TButton", background=accent_color, foreground="white")

    def show_view(self, view_name: str):
        """显示视图"""
        # 隐藏当前视图
        if self.current_view:
            self.current_view.pack_forget()

        # 显示新视图
        self.current_view = self.views[view_name]
        self.current_view.pack(fill=tk.BOTH, expand=True)

        # 更新侧边栏
        self.sidebar.set_view(view_name)

        self.current_view_name = view_name

    def _on_view_change(self, view_name: str):
        """视图切换"""
        self.show_view(view_name)

    def _on_add_task(self):
        """添加任务"""
        dialog = TaskDialog(
            self,
            tags=[t.name for t in self.data_manager.get_all_tags()],
            projects=[p.name for p in self.data_manager.get_all_projects()]
        )
        result = dialog.get_result()

        if result:
            task_id = self.data_manager.next_task_id()
            from src.models import Task
            task = Task(id=task_id, **result)
            self.data_manager.add_task(task)
            self.refresh_current_view()
            self._update_stats()

    def _on_task_edit(self, task):
        """编辑任务"""
        dialog = TaskDialog(
            self,
            task=task,
            tags=[t.name for t in self.data_manager.get_all_tags()],
            projects=[p.name for p in self.data_manager.get_all_projects()]
        )
        result = dialog.get_result()

        if result:
            for key, value in result.items():
                setattr(task, key, value)
            task.touch()
            self.data_manager.update_task(task)
            self.refresh_current_view()

    def _on_task_complete(self, task):
        """完成任务"""
        if task.is_completed:
            task.mark_pending()
        else:
            task.mark_completed()
        self.data_manager.update_task(task)
        self._update_stats()

    def _on_task_delete(self, task):
        """删除任务"""
        if messagebox.askyesno("确认", f"确定要删除任务「{task.title}」吗？"):
            self.data_manager.remove_task(task.id)
            self.refresh_current_view()
            self._update_stats()

    def _on_filter_change(self):
        """筛选变化"""
        # 列表视图有独立的筛选器
        if self.current_view_name == VIEW_LIST:
            # 同步侧边栏的筛选器到列表视图
            self.current_view.filter_status.set(self.sidebar.status_filter_var.get())
            self.current_view.filter_priority.set(self.sidebar.priority_filter_var.get())
            self.current_view.refresh()

    def _on_backup(self):
        """备份数据"""
        backup_path = self.backup_service.create_backup()
        messagebox.showinfo("备份成功", f"备份已创建：\n{backup_path}")

    def _on_export(self):
        """导出数据"""
        from pathlib import Path
        export_path = Path.home() / f"mytodolist_export_{date.today()}.json"
        if self.backup_service.export_to_json(export_path):
            messagebox.showinfo("导出成功", f"数据已导出到：\n{export_path}")

    def _on_manage_tags(self):
        """管理标签"""
        messagebox.showinfo("功能开发中", "标签管理功能正在开发中...")

    def _on_manage_projects(self):
        """管理项目"""
        messagebox.showinfo("功能开发中", "项目管理功能正在开发中...")

    def _on_about(self):
        """关于"""
        about_text = f"""{self.app_config.name} v{self.app_config.version}

一个简洁高效的桌面任务管理工具。

数据存储位置：
{self.app_config.data_dir}"""
        messagebox.showinfo("关于", about_text)

    def refresh_current_view(self):
        """刷新当前视图"""
        if self.current_view:
            self.current_view.refresh()

    def _on_data_changed(self, event_type: str, data):
        """数据变更回调 - 同步日视图和周视图"""
        # 刷新日视图和周视图
        if VIEW_DAILY in self.views:
            self.views[VIEW_DAILY].refresh()
        if VIEW_WEEKLY in self.views:
            self.views[VIEW_WEEKLY].refresh()

    def _update_stats(self):
        """更新统计信息"""
        today_tasks = self.task_service.get_today_tasks()
        total = len(today_tasks)
        pending = len([t for t in today_tasks if t.status == "pending"])
        completed = len([t for t in today_tasks if t.status == "completed"])
        self.sidebar.update_stats(total, pending, completed)

    def center_window(self):
        """窗口居中"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def on_close(self):
        """关闭窗口"""
        # 保存数据
        self.data_manager.save()

        # 自动备份
        if self.app_config.backup.enabled:
            self.backup_service.auto_backup()

        # 保存窗口状态
        self.app_config.save_window_state(self.geometry())
        self.app_config.save()

        self.destroy()
