"""
内存缓存模块
"""
from typing import List, Optional
from src.models import Task, Tag, Project
from src.config import Config


class DataCache:
    """数据缓存 - 单例模式"""

    _instance: Optional['DataCache'] = None

    def __new__(cls) -> 'DataCache':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._tasks = []
            cls._instance._tags = []
            cls._instance._projects = []
            cls._instance._task_map = {}
        return cls._instance

    def __init__(self):
        """初始化缓存"""
        pass

    @property
    def tasks(self) -> List[Task]:
        """获取所有任务"""
        return self._tasks

    @tasks.setter
    def tasks(self, value: List[Task]) -> None:
        """设置任务列表"""
        self._tasks = value
        self._task_map = {task.id: task for task in value}

    @property
    def tags(self) -> List[Tag]:
        """获取所有标签"""
        return self._tags

    @tags.setter
    def tags(self, value: List[Tag]) -> None:
        """设置标签列表"""
        self._tags = value

    @property
    def projects(self) -> List[Project]:
        """获取所有项目"""
        return self._projects

    @projects.setter
    def projects(self, value: List[Project]) -> None:
        """设置项目列表"""
        self._projects = value

    # 任务操作
    def add_task(self, task: Task) -> None:
        """添加任务"""
        self._tasks.append(task)
        self._task_map[task.id] = task

    def remove_task(self, task_id: int) -> None:
        """移除任务"""
        task = self._task_map.pop(task_id, None)
        if task:
            self._tasks = [t for t in self._tasks if t.id != task_id]

    def get_task(self, task_id: int) -> Optional[Task]:
        """根据 ID 获取任务"""
        return self._task_map.get(task_id)

    def update_task(self, task: Task) -> None:
        """更新任务"""
        if task.id in self._task_map:
            for i, t in enumerate(self._tasks):
                if t.id == task.id:
                    self._tasks[i] = task
                    break
            self._task_map[task.id] = task

    # 标签操作
    def add_tag(self, tag: Tag) -> None:
        """添加标签"""
        self._tags.append(tag)

    def remove_tag(self, tag_id: int) -> None:
        """移除标签"""
        self._tags = [t for t in self._tags if t.id != tag_id]

    def get_tag(self, tag_id: int) -> Optional[Tag]:
        """根据 ID 获取标签"""
        for tag in self._tags:
            if tag.id == tag_id:
                return tag
        return None

    def get_tag_by_name(self, name: str) -> Optional[Tag]:
        """根据名称获取标签"""
        for tag in self._tags:
            if tag.name == name:
                return tag
        return None

    # 项目操作
    def add_project(self, project: Project) -> None:
        """添加项目"""
        self._projects.append(project)

    def remove_project(self, project_id: int) -> None:
        """移除项目"""
        self._projects = [p for p in self._projects if p.id != project_id]

    def get_project(self, project_id: int) -> Optional[Project]:
        """根据 ID 获取项目"""
        for project in self._projects:
            if project.id == project_id:
                return project
        return None

    def get_project_by_name(self, name: str) -> Optional[Project]:
        """根据名称获取项目"""
        for project in self._projects:
            if project.name == name:
                return project
        return None

    # 筛选操作
    def filter_tasks_by_status(self, status: str) -> List[Task]:
        """按状态筛选任务"""
        return [t for t in self._tasks if t.status == status]

    def filter_tasks_by_priority(self, priority: str) -> List[Task]:
        """按优先级筛选任务"""
        return [t for t in self._tasks if t.priority == priority]

    def filter_tasks_by_tag(self, tag: str) -> List[Task]:
        """按标签筛选任务"""
        return [t for t in self._tasks if tag in t.tags]

    def filter_tasks_by_project(self, project: str) -> List[Task]:
        """按项目筛选任务"""
        return [t for t in self._tasks if t.project == project]

    def search_tasks(self, keyword: str) -> List[Task]:
        """搜索任务"""
        keyword_lower = keyword.lower()
        return [
            t for t in self._tasks
            if keyword_lower in t.title.lower() or keyword_lower in t.description.lower()
        ]

    def clear(self) -> None:
        """清空缓存"""
        self._tasks.clear()
        self._tags.clear()
        self._projects.clear()
        self._task_map.clear()
