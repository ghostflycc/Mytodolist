"""
任务服务 - 任务业务逻辑
"""
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from src.models import Task, TaskStatus, TaskPriority
from src.data import DataManager
from src.config import STATUS_LABELS, PRIORITY_LABELS


class TaskService:
    """任务服务"""

    def __init__(self, data_manager: DataManager):
        """
        初始化任务服务

        Args:
            data_manager: 数据管理器
        """
        self.data_manager = data_manager

    def create_task(self, title: str, description: str = "", priority: str = TaskPriority.MEDIUM.value,
                    due_date: Optional[str] = None, due_time: Optional[str] = None,
                    tags: Optional[List[str]] = None, project: Optional[str] = None,
                    recurring: Optional[Dict[str, Any]] = None) -> Task:
        """
        创建新任务

        Args:
            title: 任务标题
            description: 任务描述
            priority: 优先级
            due_date: 截止日期
            due_time: 截止时间
            tags: 标签列表
            project: 所属项目
            recurring: 周期配置

        Returns:
            创建的任务
        """
        task_id = self.data_manager.next_task_id()
        task = Task(
            id=task_id,
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            due_time=due_time,
            tags=tags or [],
            project=project,
            recurring=recurring
        )
        return self.data_manager.add_task(task)

    def complete_task(self, task_id: int) -> bool:
        """
        完成任务

        Args:
            task_id: 任务 ID

        Returns:
            是否成功
        """
        task = self.data_manager.get_task(task_id)
        if task:
            task.mark_completed()
            self.data_manager.update_task(task)
            return True
        return False

    def reopen_task(self, task_id: int) -> bool:
        """
        重新打开任务

        Args:
            task_id: 任务 ID

        Returns:
            是否成功
        """
        task = self.data_manager.get_task(task_id)
        if task:
            task.mark_pending()
            self.data_manager.update_task(task)
            return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """
        删除任务

        Args:
            task_id: 任务 ID

        Returns:
            是否成功
        """
        return self.data_manager.remove_task(task_id)

    def update_task(self, task_id: int, **kwargs) -> Optional[Task]:
        """
        更新任务

        Args:
            task_id: 任务 ID
            **kwargs: 要更新的字段

        Returns:
            更新后的任务
        """
        task = self.data_manager.get_task(task_id)
        if task:
            for key, value in kwargs.items():
                if hasattr(task, key):
                    setattr(task, key, value)
            task.touch()
            self.data_manager.update_task(task)
            return task
        return None

    def get_today_tasks(self) -> List[Task]:
        """获取今天的任务"""
        return self.data_manager.get_tasks_by_date(date.today())

    def get_week_tasks(self) -> List[Task]:
        """获取本周的任务"""
        today = date.today()
        start_of_week = today - datetime(today.year, today.month, today.day).weekday() * (today.isoweekday() - 1) * (1 if today.isoweekday() != 1 else 0)
        end_of_week = start_of_week + datetime.timedelta(days=6)
        return self.data_manager.get_tasks_by_date_range(start_of_week, end_of_week)

    def get_month_tasks(self) -> List[Task]:
        """获取本月任务"""
        today = date.today()
        start_of_month = date(today.year, today.month, 1)
        # 下个月第一天减一天是本月最后一天
        if today.month == 12:
            end_of_month = date(today.year + 1, 1, 1) - datetime.timedelta(days=1)
        else:
            end_of_month = date(today.year, today.month + 1, 1) - datetime.timedelta(days=1)
        return self.data_manager.get_tasks_by_date_range(start_of_month, end_of_month)

    def get_overdue_tasks(self) -> List[Task]:
        """获取过期任务"""
        tasks = self.data_manager.get_all_tasks()
        return [t for t in tasks if t.is_over]

    def get_upcoming_tasks(self, days: int = 7) -> List[Task]:
        """
        获取即将到期的任务

        Args:
            days: 天数

        Returns:
            任务列表
        """
        today = date.today()
        end_date = today + datetime.timedelta(days=days)
        tasks = self.data_manager.get_tasks_by_date_range(today, end_date)
        return [t for t in tasks if not t.is_completed]

    def get_high_priority_tasks(self) -> List[Task]:
        """获取高优先级任务"""
        return self.data_manager.filter_tasks(priority=TaskPriority.HIGH.value)

    def get_status_summary(self) -> Dict[str, int]:
        """获取状态汇总"""
        tasks = self.data_manager.get_all_tasks()
        summary = {}
        for status in TaskStatus:
            summary[status.value] = 0

        for task in tasks:
            if task.status in summary:
                summary[task.status] += 1

        return summary
