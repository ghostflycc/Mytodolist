"""
任务对话框组件
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from typing import Optional, Dict, Any, List
from src.models import Task
from src.config import (
    STATUS_PENDING, STATUS_IN_PROGRESS,
    PRIORITY_LOW, PRIORITY_MEDIUM, PRIORITY_HIGH,
    FREQUENCY_DAILY, FREQUENCY_WEEKLY, FREQUENCY_MONTHLY
)


class TaskDialog(tk.Toplevel):
    """任务编辑对话框"""

    def __init__(self, parent, task: Optional[Task] = None,
                 tags: Optional[List[str]] = None,
                 projects: Optional[List[str]] = None,
                 **kwargs):
        """
        初始化对话框

        Args:
            parent: 父窗口
            task: 要编辑的任务，None 则创建新任务
            tags: 可用标签列表
            projects: 可用项目列表
        """
        super().__init__(parent, **kwargs)
        self.task = task
        self.available_tags = tags or []
        self.available_projects = projects or []
        self.result = None

        self.title("编辑任务" if task else "新建任务")
        self.geometry("600x650")
        self.resizable(True, True)
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

        # 如果是编辑模式，填充数据
        if task:
            self.fill_task_data(task)

        # 居中显示
        self.center_window()

    def setup_ui(self):
        """设置 UI"""
        # 主容器
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        ttk.Label(
            main_frame,
            text="标题 *",
            font=("Microsoft YaHei UI", 10)
        ).pack(anchor=tk.W, pady=(0, 5))

        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(main_frame, textvariable=self.title_var, font=("Microsoft YaHei UI", 10))
        self.title_entry.pack(fill=tk.X, pady=(0, 15))

        # 描述
        ttk.Label(
            main_frame,
            text="描述",
            font=("Microsoft YaHei UI", 10)
        ).pack(anchor=tk.W, pady=(0, 5))

        self.desc_text = tk.Text(main_frame, height=5, font=("Microsoft YaHei UI", 9))
        self.desc_text.pack(fill=tk.X, pady=(0, 15))

        # 优先级和状态
        row_frame = ttk.Frame(main_frame)
        row_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(row_frame, text="优先级:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.priority_var = tk.StringVar(value=PRIORITY_MEDIUM)
        priority_cb = ttk.Combobox(
            row_frame,
            textvariable=self.priority_var,
            values=[PRIORITY_LOW, PRIORITY_MEDIUM, PRIORITY_HIGH],
            state="readonly",
            width=12
        )
        priority_cb.pack(side=tk.LEFT, padx=(8, 20))

        ttk.Label(row_frame, text="状态:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.status_var = tk.StringVar(value=STATUS_PENDING)
        status_cb = ttk.Combobox(
            row_frame,
            textvariable=self.status_var,
            values=[STATUS_PENDING, STATUS_IN_PROGRESS, "completed"],
            state="readonly",
            width=12
        )
        status_cb.pack(side=tk.LEFT, padx=(8, 0))

        # 截止日期和时间
        row_frame2 = ttk.Frame(main_frame)
        row_frame2.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(row_frame2, text="截止日期:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)

        self.due_date_var = tk.StringVar()
        self.due_date_entry = ttk.Entry(row_frame2, textvariable=self.due_date_var, width=15)
        self.due_date_entry.pack(side=tk.LEFT, padx=(8, 15))
        self.due_date_entry.insert(0, date.today().strftime("%Y-%m-%d"))

        ttk.Label(row_frame2, text="截止时间:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)

        self.due_time_var = tk.StringVar()
        self.due_time_entry = ttk.Entry(row_frame2, textvariable=self.due_time_var, width=10)
        self.due_time_entry.pack(side=tk.LEFT, padx=(8, 0))
        self.due_time_entry.insert(0, "12:00")

        # 标签
        ttk.Label(
            main_frame,
            text="标签 (用逗号分隔)",
            font=("Microsoft YaHei UI", 10)
        ).pack(anchor=tk.W, pady=(0, 5))

        self.tags_var = tk.StringVar()
        self.tags_entry = ttk.Entry(main_frame, textvariable=self.tags_var, font=("Microsoft YaHei UI", 10))
        self.tags_entry.pack(fill=tk.X, pady=(0, 15))

        # 项目
        ttk.Label(main_frame, text="项目:", font=("Microsoft YaHei UI", 10)).pack(anchor=tk.W, pady=(0, 5))

        self.project_var = tk.StringVar()
        project_values = [""] + self.available_projects
        self.project_cb = ttk.Combobox(
            main_frame,
            textvariable=self.project_var,
            values=project_values,
            state="readonly"
        )
        self.project_cb.pack(fill=tk.X, pady=(0, 15))

        # 周期设置
        recurring_frame = ttk.LabelFrame(main_frame, text="周期任务设置", padding=10)
        recurring_frame.pack(fill=tk.X, pady=(0, 15))

        self.recurring_var = tk.BooleanVar(value=False)
        self.recurring_check = ttk.Checkbutton(
            recurring_frame,
            text="启用周期任务",
            variable=self.recurring_var,
            command=self._on_recurring_toggle
        )
        self.recurring_check.pack(anchor=tk.W)

        # 周期选项
        recurring_options_frame = ttk.Frame(recurring_frame)
        recurring_options_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(recurring_options_frame, text="频率:").pack(side=tk.LEFT)
        self.frequency_var = tk.StringVar(value=FREQUENCY_WEEKLY)
        self.frequency_cb = ttk.Combobox(
            recurring_options_frame,
            textvariable=self.frequency_var,
            values=[FREQUENCY_DAILY, FREQUENCY_WEEKLY, FREQUENCY_MONTHLY],
            state="readonly",
            width=12
        )
        self.frequency_cb.pack(side=tk.LEFT, padx=(8, 0))

        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        ttk.Button(button_frame, text="取消", command=self._on_cancel).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="保存", command=self._on_save).pack(side=tk.RIGHT)

        # 初始禁用周期选项
        self._on_recurring_toggle()

    def fill_task_data(self, task: Task):
        """填充任务数据"""
        self.title_var.set(task.title)
        self.desc_text.insert(tk.END, task.description)
        self.priority_var.set(task.priority)
        self.status_var.set(task.status)
        self.due_date_var.set(task.due_date or "")
        self.due_time_var.set(task.due_time or "")
        self.tags_var.set(", ".join(task.tags))
        self.project_var.set(task.project or "")

        # 周期设置
        if task.recurring:
            self.recurring_var.set(True)
            self.frequency_var.set(task.recurring.get("frequency", FREQUENCY_WEEKLY))
            self._on_recurring_toggle()

    def _on_recurring_toggle(self):
        """周期任务切换"""
        enable = self.recurring_var.get()
        state = "normal" if enable else "disabled"
        self.frequency_cb.configure(state=state)

    def _on_save(self):
        """保存按钮点击"""
        title = self.title_var.get().strip()
        if not title:
            messagebox.showwarning("警告", "请输入任务标题")
            return

        description = self.desc_text.get("1.0", tk.END).strip()
        priority = self.priority_var.get()
        status = self.status_var.get()
        due_date = self.due_date_var.get().strip()
        due_time = self.due_time_var.get().strip()
        tags = [t.strip() for t in self.tags_var.get().split(",") if t.strip()]
        project = self.project_var.get() or None

        # 构建结果
        result = {
            "title": title,
            "description": description,
            "priority": priority,
            "status": status,
            "due_date": due_date if due_date else None,
            "due_time": due_time if due_time else None,
            "tags": tags,
            "project": project
        }

        # 周期配置
        if self.recurring_var.get():
            result["recurring"] = {
                "frequency": self.frequency_var.get(),
                "interval": 1,
                "next_run": due_date if due_date else date.today().strftime("%Y-%m-%d")
            }

        self.result = result
        self.destroy()

    def _on_cancel(self):
        """取消按钮点击"""
        self.result = None
        self.destroy()

    def center_window(self):
        """窗口居中"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def get_result(self) -> Optional[Dict[str, Any]]:
        """获取结果"""
        self.wait_window()
        return self.result
