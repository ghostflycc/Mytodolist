"""
任务数据模型
"""
from datetime import datetime, date, time
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
from uuid import uuid4
from .enums import TaskStatus, TaskPriority, Frequency


@dataclass
class RecurringConfig:
    """周期配置"""
    frequency: str = Frequency.WEEKLY.value
    interval: int = 1
    weekday: Optional[int] = None
    month_day: Optional[int] = None
    next_run: Optional[str] = None


@dataclass
class Task:
    """任务数据模型"""

    id: int
    title: str
    description: str = ""
    status: str = TaskStatus.PENDING.value
    priority: str = TaskPriority.MEDIUM.value
    due_date: Optional[str] = None
    due_time: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    project: Optional[str] = None
    recurring: Optional[Dict[str, Any]] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    completed_at: Optional[str] = None

    def __post_init__(self):
        """初始化后处理"""
        if self.created_at is None:
            self.created_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        if self.updated_at is None:
            self.updated_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    @property
    def is_recurring(self) -> bool:
        """是否为周期任务"""
        return self.recurring is not None

    @property
    def is_completed(self) -> bool:
        """是否已完成"""
        return self.status == TaskStatus.COMPLETED.value

    @property
    def is_overdue(self) -> bool:
        """是否已过期"""
        if not self.due_date or self.is_completed:
            return False
        try:
            due_date = datetime.strptime(self.due_date, "%Y-%m-%d").date()
            return due_date < date.today()
        except Exception:
            return False

    def mark_completed(self) -> None:
        """标记为已完成"""
        self.status = TaskStatus.COMPLETED.value
        self.completed_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        self.touch()

    def mark_pending(self) -> None:
        """标记为待办"""
        self.status = TaskStatus.PENDING.value
        self.completed_at = None
        self.touch()

    def touch(self) -> None:
        """更新修改时间"""
        self.updated_at = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Task':
        """从字典创建"""
        return cls(**data)

    def clone(self) -> 'Task':
        """克隆任务"""
        new_id = abs(hash(str(uuid4()))) % (10 ** 8)
        data = self.to_dict()
        data["id"] = new_id
        data["created_at"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        data["updated_at"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        data["completed_at"] = None
        return cls(**data)
