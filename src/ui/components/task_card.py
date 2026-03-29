"""
任务卡片组件
"""
import tkinter as tk
from tkinter import ttk
from datetime import datetime
from typing import Optional, Callable
from src.models import Task
from src.config import (
    STATUS_LABELS, STATUS_COLORS,
    PRIORITY_LABELS, PRIORITY_COLORS
)


class TaskCard(ttk.Frame):
    """任务卡片组件"""

    def __init__(self, parent, task: Task, on_edit: Optional[Callable] = None,
                 on_complete: Optional[Callable] = None, on_delete: Optional[Callable] = None,
                 **kwargs):
        """
        初始化任务卡片

        Args:
            parent: 父容器
            task: 任务对象
            on_edit: 编辑回调
            on_complete: 完成回调
            on_delete: 删除回调
        """
        super().__init__(parent, **kwargs)
        self.task = task
        self.on_edit = on_edit
        self.on_complete = on_complete
        self.on_delete = on_delete

        self.setup_ui()
        self.update_content()

    def setup_ui(self):
        """设置 UI"""
        self.configure(style="TaskCard.TFrame")

        # 主容器
        container = ttk.Frame(self)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        # 左侧：复选框和标题
        left_frame = ttk.Frame(container)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 复选框
        self.check_var = tk.BooleanVar(value=self.task.is_completed)
        self.check_btn = ttk.Checkbutton(
            left_frame,
            variable=self.check_var,
            command=self._on_check,
            style="TaskCheck.TCheckbutton"
        )
        self.check_btn.pack(side=tk.LEFT, padx=(0, 8))

        # 标题和描述
        info_frame = ttk.Frame(left_frame)
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.title_label = ttk.Label(
            info_frame,
            text=self.task.title,
            font=("Microsoft YaHei UI", 11, "bold" if self.task.priority == "high" else "normal"),
            style="TaskTitle.TLabel"
        )
        self.title_label.pack(anchor=tk.W)

        if self.task.description:
            self.desc_label = ttk.Label(
                info_frame,
                text=self.task.description,
                font=("Microsoft YaHei UI", 9),
                style="TaskDesc.TLabel"
            )
            self.desc_label.pack(anchor=tk.W)

        # 元数据标签
        meta_frame = ttk.Frame(left_frame)
        meta_frame.pack(fill=tk.X, pady=(4, 0))

        # 截止日期
        if self.task.due_date:
            self.date_label = ttk.Label(
                meta_frame,
                text=f"📅 {self.task.due_date}",
                font=("Microsoft YaHei UI", 8),
                style="TaskMeta.TLabel"
            )
            self.date_label.pack(side=tk.LEFT, padx=(0, 8))

        # 标签
        for tag in self.task.tags[:3]:
            tag_label = ttk.Label(
                meta_frame,
                text=f"#{tag}",
                font=("Microsoft YaHei UI", 8),
                style="TaskTag.TLabel"
            )
            tag_label.pack(side=tk.LEFT, padx=(0, 4))

        # 右侧：操作按钮
        right_frame = ttk.Frame(container)
        right_frame.pack(side=tk.RIGHT)

        # 完成按钮
        if self.on_complete and not self.task.is_completed:
            complete_btn = ttk.Button(
                right_frame,
                text="✓",
                width=3,
                command=lambda: self._on_complete(),
                style="TaskComplete.TButton"
            )
            complete_btn.pack(side=tk.LEFT, padx=2)

        # 编辑按钮
        if self.on_edit:
            edit_btn = ttk.Button(
                right_frame,
                text="✏️",
                width=3,
                command=lambda: self._on_edit(),
                style="TaskEdit.TButton"
            )
            edit_btn.pack(side=tk.LEFT, padx=2)

        # 删除按钮
        if self.on_delete:
            delete_btn = ttk.Button(
                right_frame,
                text="✕",
                width=3,
                command=lambda: self._on_delete(),
                style="TaskDelete.TButton"
            )
            delete_btn.pack(side=tk.LEFT, padx=2)

        # 分隔线
        separator = ttk.Separator(self, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, padx=10)

    def update_content(self):
        """更新内容"""
        self.check_var.set(self.task.is_completed)

        # 根据状态设置标题样式
        if self.task.is_completed:
            self.title_label.configure(style="TaskTitleCompleted.TLabel")
        elif self.task.status == "in_progress":
            self.title_label.configure(style="TaskTitleInProgress.TLabel")
        else:
            self.title_label.configure(style="TaskTitle.TLabel")

    def _on_check(self):
        """复选框点击事件"""
        if self.on_complete:
            self.on_complete()

    def _on_complete(self):
        """完成按钮点击事件"""
        if self.on_complete:
            self.on_complete()

    def _on_edit(self):
        """编辑按钮点击事件"""
        if self.on_edit:
            self.on_edit(self.task)

    def _on_delete(self):
        """删除按钮点击事件"""
        if self.on_delete:
            self.on_delete(self.task)

    def refresh(self):
        """刷新卡片"""
        self.update_content()
