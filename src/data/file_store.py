"""
YAML 文件存储模块
"""
from pathlib import Path
from typing import List, Dict, Any, Optional
from src.models import Task, Tag, Project
from src.config import Config


class FileStore:
    """YAML 文件存储"""

    def __init__(self, config: Optional[Config] = None):
        """
        初始化文件存储

        Args:
            config: 配置对象
        """
        self.config = config or Config()

    def _ensure_data_dir(self) -> Path:
        """确保数据目录存在"""
        data_dir = self.config.data_dir
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir

    def _read_yaml(self, file_path: Path) -> Dict[str, Any]:
        """
        读取 YAML 文件

        Args:
            file_path: 文件路径

        Returns:
            解析后的数据字典
        """
        if not file_path.exists():
            return {}

        try:
            import yaml
            with open(file_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except ImportError:
            # PyYAML 不可用，回退到 json
            try:
                import json
                with open(file_path.with_suffix(".json"), "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"读取文件失败: {e}")
                return {}

    def _write_yaml(self, file_path: Path, data: Dict[str, Any]) -> None:
        """
        写入 YAML 文件

        Args:
            file_path: 文件路径
            data: 要写入的数据
        """
        self._ensure_data_dir()

        try:
            import yaml
            with open(file_path, "w", encoding="utf-8") as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
        except ImportError:
            # PyYAML 不可用，使用 JSON
            try:
                import json
                with open(file_path.with_suffix(".json"), "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"写入文件失败: {e}")

    # 任务操作
    def load_tasks(self) -> List[Task]:
        """加载任务数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "tasks.yaml"

        data = self._read_yaml(file_path)
        tasks_list = data.get("tasks", [])

        tasks = []
        for task_data in tasks_list:
            try:
                tasks.append(Task.from_dict(task_data))
            except Exception as e:
                print(f"解析任务失败: {e}")

        return tasks

    def save_tasks(self, tasks: List[Task]) -> None:
        """保存任务数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "tasks.yaml"

        data = {
            "tasks": [task.to_dict() for task in tasks]
        }

        self._write_yaml(file_path, data)

    # 标签操作
    def load_tags(self) -> List[Tag]:
        """加载标签数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "tags.yaml"

        data = self._read_yaml(file_path)
        tags_list = data.get("tags", [])

        tags = []
        for tag_data in tags_list:
            try:
                tags.append(Tag.from_dict(tag_data))
            except Exception as e:
                print(f"解析标签失败: {e}")

        return tags

    def save_tags(self, tags: List[Tag]) -> None:
        """保存标签数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "tags.yaml"

        data = {
            "tags": [tag.to_dict() for tag in tags]
        }

        self._write_yaml(file_path, data)

    # 项目操作
    def load_projects(self) -> List[Project]:
        """加载数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "projects.yaml"

        data = self._read_yaml(file_path)
        projects_list = data.get("projects", [])

        projects = []
        for project_data in projects_list:
            try:
                projects.append(Project.from_dict(project_data))
            except Exception as e:
                print(f"解析项目失败: {e}")

        return projects

    def save_projects(self, projects: List[Project]) -> None:
        """保存项目数据"""
        data_dir = self._ensure_data_dir()
        file_path = data_dir / "projects.yaml"

        data = {
            "projects": [project.to_dict() for project in projects]
        }

        self._write_yaml(file_path, data)

    # 批量操作
    def load_all(self) -> tuple[List[Task], List[Tag], List[Project]]:
        """加载所有数据"""
        return self.load_tasks(), self.load_tags(), self.load_projects()

    def save_all(self, tasks: List[Task], tags: List[Tag], projects: List[Project]) -> None:
        """保存所有数据"""
        self.save_tasks(tasks)
        self.save_tags(tags)
        self.save_projects(projects)
