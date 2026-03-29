"""
列表视图
"""
import tkinter as tk
from tkinter import ttk
from typing import List, Optional, Callable
from src.models import Task
from src.config import STATUS_LABELS, PRIORITY_LABELS


class ListView(ttk.Frame):
    """列表视图"""

    def __init__(self, parent, data_manager, **kwargs):
        """
        初始化列表视图

        Args:
            parent: 父容器
            data_manager: 数据管理器
        """
        super().__init__(parent, **kwargs)
        self.data_manager = data_manager
        self.task_cards = {}

        # 筛选条件
        self.filter_status = tk.StringVar(value="all")
        self.filter_priority = tk.StringVar(value="all")
        self.search_keyword = tk.StringVar(value="")

        # 排序
        self.sort_by = tk.StringVar(value="due_date")

        # 回调函数
        self.on_task_edit: Optional[Callable] = None
        self.on_task_complete: Optional[Callable] = None
        self.on_task_delete: Optional[Callable] = None

        self.setup_ui()
        self.refresh()

    def setup_ui(self):
        """设置 UI"""
        # 搜索框
        search_frame = ttk.Frame(self)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT, padx=(0, 5))
        search_entry = ttk.Entry(search_frame, textvariable=self.search_keyword, width=30)
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind("<KeyRelease>", lambda e: self._on_search())

        ttk.Button(search_frame, text="搜索", command=self._on_search).pack(side=tk.LEFT)

        # 筛选和排序栏
        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="状态:").pack(side=tk.LEFT, padx=(0, 5))
        status_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_status,
            values=["all", "pending", "in_progress", "completed"],
            state="readonly",
            width=12
        )
        status_cb.pack(side=tk.LEFT, padx=(0, 15))
        status_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter_change())

        ttk.Label(filter_frame, text="优先级:").pack(side=tk.LEFT, padx=(0, 5))
        priority_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_priority,
            values=["all", "high", "medium", "low"],
            state="readonly",
            width=12
        )
        priority_cb.pack(side=tk.LEFT, padx=(0, 15))
        priority_cb.bind("<<ComboboxSelected>>", lambda e: self._on_filter_change())

        ttk.Label(filter_frame, text="排序:").pack(side=tk.LEFT, padx=(0, 5))
        sort_cb = ttk.Combobox(
            filter_frame,
            textvariable=self.sort_by,
            values=["due_date", "priority", "created_at", "title"],
            state="readonly",
            width=12
        )
        sort_cb.pack(side=tk.LEFT, padx=(0, 15))
        sort_cb.bind("<<ComboboxSelected>>", lambda e: self.refresh())

        # 任务数量标签
        self.count_label = ttk.Label(filter_frame, text="共 0 个任务")
        self.count_label.pack(side=tk.RIGHT)

        # 任务列表容器
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True)

        # 滚动条和画布
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        canvas = tk.Canvas(list_frame, yscrollcommand=scrollbar.set, bg="#f5f5f5")
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar.config(command=canvas.yview)

        # 任务列表容器（放在canvas中）
        self.tasks_container = tk.Frame(canvas, bg="#f5f5f5")
        canvas_window = canvas.create_window((0, 0), window=self.tasks_container, anchor="nw")

        # 更新滚动区域
        self.tasks_container.bind("<Configure>", lambda e: canvas.config(scrollregion=canvas.bbox("all")))

    def refresh(self):
        """刷新视图"""
        self._load_tasks()

    def _load_tasks(self):
        """加载任务"""
        # 清除现有卡片
        for widget in self.tasks_container.winfo_children():
            widget.destroy()
        self.task_cards.clear()

        # 获取所有任务
        tasks = self.data_manager.get_all_tasks()

        # 应用筛选
        if self.filter_status.get() != "all":
            tasks = [t for t in tasks if t.status == self.filter_status.get()]
        if self.filter_priority.get() != "all":
            tasks = [t for t in tasks if t.priority == self.filter_priority.get()]

        # 应用搜索
        keyword = self.search_keyword.get().lower()
        if keyword:
            tasks = [
                t for t in tasks
                if keyword in t.title.lower() or keyword in t.description.lower()
            ]

        # 排序
        sort_key = self.sort_by.get()
        if sort_key == "due_date":
            tasks.sort(key=lambda t: (t.due_date or "9999-12-31", t.title))
        elif sort_key == "priority":
            priority_order = {"high": 0, "medium": 1, "low": 2}
            tasks.sort(key=lambda t: (priority_order.get(t.priority, 1), t.title))
        elif sort_key == "created_at":
            tasks.sort(key=lambda t: (t.created_at or "", t.title), reverse=True)
        elif sort_key == "title":
            tasks.sort(key=lambda t: t.title)

        # 更新数量标签
        self.count_label.configure(text=f"共 {len(tasks)} 个任务")

        # 创建任务卡片
        for task in tasks:
            self._create_task_card(task)

        # 如果没有任务，显示提示
        if not tasks:
            empty_label = ttk.Label(
                self.tasks_container,
                text="没有符合条件的任务",
                font=("Microsoft YaHei UI", 12),
                background="#f5f5f5",
                foreground="#999"
            )
            empty_label.pack(pady=50)

    def _create_task_card(self, task: Task):
        """创建任务卡片"""
        from ..components import TaskCard

        card = TaskCard(
            self.tasks_container,
            task,
            on_edit=self._on_task_edit,
            on_complete=lambda t=task: self._on_task_complete(t),
            on_delete=lambda t=task: self._on_task_delete(t)
        )
        card.pack(fill=tk.X, padx=5, pady=2)
        self.task_cards[task.id] = card

    def _on_search(self):
        """搜索"""
        self._load_tasks()

    def _on_filter_change(self):
        """筛选变化"""
        self._load_tasks()

    def _on_task_edit(self, task: Task):
        """编辑任务"""
        if self.on_task_edit:
            self.on_task_edit(task)

    def _on_task_complete(self, task: Task):
        """完成任务"""
        if self.on_task_complete:
            self.on_task_complete(task)
        self.refresh()

    def _on_task_delete(self, task: Task):
        """删除任务"""
        if self.on_task_delete:
            self.on_task_delete(task)
        self.refresh()

    def set_callbacks(self, on_edit, on_complete, on_delete):
        """设置回调函数"""
        self.on_task_edit = on_edit
        self.on_task_complete = on_complete
        self.on_task_delete = on_delete
