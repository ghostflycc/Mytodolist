"""
数据管理器 - 核心数据管理类
"""
from datetime import datetime, date
from typing import List, Optional, Callable, Any
from src.models import Task, Tag, Project
from src.config import Config
from .cache import DataCache
from .file_store import FileStore


class DataManager:
    """数据管理器 - 单例模式"""

    _instance: Optional['DataManager'] = None

    def __new__(cls, config: Optional[Config] = None) -> 'DataManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config = config or Config()
            cls._instance._cache = DataCache()
            cls._instance._file_store = FileStore(cls._instance._config)
            cls._instance._dirty = False
            cls._instance._listeners = []
        return cls._instance

    def __init__(self, config: Optional[Config] = None):
        """初始化数据管理器"""
        pass

    # 数据加载与保存
    def load(self) -> None:
        """加载所有数据"""
        try:
            tasks, tags, projects = self._file_store.load_all()
            self._cache.tasks = tasks
            self._cache.tags = tags
            self._cache.projects = projects
            self._dirty = False
            print(f"数据加载成功: {len(tasks)} 个任务, {len(tags)} 个标签, {len(projects)} 个项目")
        except Exception as e:
            print(f"加载数据失败: {e}")
            self._cache.clear()

    def save(self) -> None:
        """保存所有数据"""
        if self._dirty:
            try:
                self._file_store.save_all(
                    self._cache.tasks,
                    self._cache.tags,
                    self._cache.projects
                )
                self._dirty = False
                print("数据保存成功")
            except Exception as e:
                print(f"保存数据失败: {e}")

    # 事件监听
    def add_listener(self, listener: Callable) -> None:
        """添加数据变更监听器"""
        self._listeners.append(listener)

    def remove_listener(self, listener: Callable) -> None:
        """移除数据变更监听器"""
        if listener in self._listeners:
            self._listeners.remove(listener)

    def _notify_listeners(self, event_type: str, data: Any = None) -> None:
        """通知所有监听器"""
        for listener in self._listeners:
            try:
                listener(event_type, data)
            except Exception as e:
                print(f"监听器调用失败: {e}")

    # 任务操作
    def add_task(self, task: Task) -> Task:
        """添加任务"""
        self._cache.add_task(task)
        self._dirty = True
        self._notify_listeners("task_added", task)
        return task

    def remove_task(self, task_id: int) -> bool:
        """移除任务"""
        task = self._cache.get_task(task_id)
        if task:
            self._cache.remove_task(task_id)
            self._dirty = True
            self._notify_listeners("task_removed", task)
            return True
        return False

    def update_task(self, task: Task) -> Task:
        """更新任务"""
        self._cache.update_task(task)
        self._dirty = True
        self._notify_listeners("task_updated", task)
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        """获取任务"""
        return self._cache.get_task(task_id)

    def get_all_tasks(self) -> List[Task]:
        """获取所有任务"""
        return self._cache.tasks.copy()

    # 标签操作
    def add_tag(self, tag: Tag) -> Tag:
        """添加标签"""
        self._cache.add_tag(tag)
        self._dirty = True
        self._notify_listeners("tag_added", tag)
        return tag

    def remove_tag(self, tag_id: int) -> bool:
        """移除标签"""
        tag = self._cache.get_tag(tag_id)
        if tag:
            self._cache.remove_tag(tag_id)
            # 更新所有使用该标签的任务
            for task in self._cache.tasks:
                if tag.name in task.tags:
                    task.tags.remove(tag.name)
                    task.touch()
            self._dirty = True
            self._notify_listeners("tag_removed", tag)
            return True
        return False

    def get_all_tags(self) -> List[Tag]:
        """获取所有标签"""
        return self._cache.tags.copy()

    def get_tag_by_name(self, name: str) -> Optional[Tag]:
        """根据名称获取标签"""
        return self._cache.get_tag_by_name(name)

    # 项目操作
    def add_project(self, project: Project) -> Project:
        """添加项目"""
        self._cache.add_project(project)
        self._dirty = True
        self._notify_listeners("project_added", project)
        return project

    def remove_project(self, project_id: int) -> bool:
        """移除项目"""
        project = self._cache.get_project(project_id)
        if project:
            self._cache.remove_project(project_id)
            # 更新所有属于该项目的任务
            for task in self._cache.tasks:
                if task.project == project.name:
                    task.project = None
                    task.touch()
            self._dirty = True
            self._notify_listeners("project_removed", project)
            return True
        return False

    def get_all_projects(self) -> List[Project]:
        """获取所有项目"""
        return self._cache.projects.copy()

    def get_project_by_name(self, name: str) -> Optional[Project]:
        """根据名称获取项目"""
        return self._cache.get_project_by_name(name)

    # 筛选与搜索
    def filter_tasks(self, status: Optional[str] = None, priority: Optional[str] = None,
                     tag: Optional[str] = None, project: Optional[str] = None) -> List[Task]:
        """
        筛选任务

        Args:
            status: 任务状态
            priority: 优先级
            tag: 标签
            project: 项目

        Returns:
            筛选后的任务列表
        """
        tasks = self._cache.tasks

        if status:
            tasks = [t for t in tasks if t.status == status]
        if priority:
            tasks = [t for t in tasks if t.priority == priority]
        if tag:
            tasks = [t for t in tasks if tag in t.tags]
        if project:
            tasks = [t for t in tasks if t.project == project]

        return tasks

    def search_tasks(self, keyword: str) -> List[Task]:
        """搜索任务"""
        return self._cache.search_tasks(keyword)

    def get_tasks_by_date(self, target_date: date) -> List[Task]:
        """获取指定日期的任务"""
        date_str = target_date.strftime("%Y-%m-%d")
        return [t for t in self._cache.tasks if t.due_date == date_str]

    def get_tasks_by_date_range(self, start_date: date, end_date: date) -> List[Task]:
        """获取日期范围内的任务"""
        tasks = []
        for task in self._cache.tasks:
            if task.due_date:
                try:
                    task_date = datetime.strptime(task.due_date, "%Y-%m-%d").date()
                    if start_date <= task_date <= end_date:
                        tasks.append(task)
                except Exception:
                    pass
        return tasks

    # 统计
    def get_statistics(self) -> dict:
        """获取统计信息"""
        total = len(self._cache.tasks)
        completed = len(self._cache.filter_tasks_by_status("completed"))
        pending = len(self._cache.filter_tasks_by_status("pending"))
        in_progress = len(self._cache.filter_tasks_by_status("in_progress"))

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "in_progress": in_progress,
            "cancelled": total - completed - pending - in_progress,
            "completion_rate": round(completed / total * 100, 2) if total > 0 else 0
        }

    # 下一 ID 生成
    def next_task_id(self) -> int:
        """生成下一个任务 ID"""
        if not self._cache.tasks:
            return 1
        return max(task.id for task in self._cache.tasks) + 1

    def next_tag_id(self) -> int:
        """生成下一个标签 ID"""
        if not self._cache.tags:
            return 1
        return max(tag.id for tag in self._cache.tags) + 1

    def next_project_id(self) -> int:
        """生成下一个项目 ID"""
        if not self._cache.projects:
            return 1
        return max(project.id for project in self._cache.projects) + 1
