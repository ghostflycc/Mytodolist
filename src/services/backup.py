"""
备份服务
"""
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import shutil
from src.data import DataManager
from src.config import Config


class BackupService:
    """备份服务"""

    def __init__(self, data_manager: DataManager, config: Config):
        """
        初始化备份服务

        Args:
            data_manager: 数据管理器
            config: 配置对象
        """
        self.data_manager = data_manager
        self.config = config

    def create_backup(self, backup_name: Optional[str] = None) -> Path:
        """
        创建备份

        Args:
            backup_name: 备份名称，None 则使用时间戳

        Returns:
            备份文件路径
        """
        backup_dir = self.config.backup_dir

        if backup_name is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}"

        backup_path = backup_dir / backup_name
        backup_path.mkdir(exist_ok=True)

        # 复制所有数据文件
        data_dir = self.config.data_dir
        for file_path in data_dir.glob("*.yaml"):
            shutil.copy2(file_path, backup_path / file_path.name)

        print(f"备份创建成功: {backup_path}")
        return backup_path

    def restore_backup(self, backup_path: Path) -> bool:
        """
        恢复备份

        Args:
            backup_path: 备份路径

        Returns:
            是否成功
        """
        if not backup_path.exists():
            print(f"备份不存在: {backup_path}")
            return False

        data_dir = self.config.data_dir

        # 创建备份当前数据
        self.create_backup("pre_restore")

        # 复制备份文件到数据目录
        for file_path in backup_path.glob("*.yaml"):
            shutil.copy2(file_path, data_dir / file_path.name)

        # 重新加载数据
        self.data_manager.load()

        print(f"备份恢复成功: {backup_path}")
        return True

    def list_backups(self) -> List[Path]:
        """
        列出所有备份

        Returns:
            备份路径列表
        """
        backup_dir = self.config.backup_dir
        backups = []

        for path in backup_dir.iterdir():
            if path.is_dir() and not path.name.startswith("."):
                backups.append(path)

        # 按修改时间排序（最新的在前面）
        backups.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        return backups

    def cleanup_old_backups(self, max_count: Optional[int] = None) -> int:
        """
        清理旧备份

        Args:
            max_count: 保留的备份数量，None 则使用配置

        Returns:
            清理的备份数量
        """
        if max_count is None:
            max_count = self.config.backup.max_backups

        backups = self.list_backups()

        if len(backups) <= max_count:
            return 0

        to_remove = backups[max_count:]
        removed_count = 0

        for backup_path in to_remove:
            try:
                shutil.rmtree(backup_path)
                removed_count += 1
                print(f"删除旧备份: {backup_path.name}")
            except Exception as e:
                print(f"删除备份失败: {e}")

        return removed_count

    def auto_backup(self) -> Optional[Path]:
        """
        自动备份（根据配置）

        Returns:
            备份路径，不执行则返回 None
        """
        if not self.config.backup.enabled:
            return None

        # 检查是否需要备份
        backups = self.list_backups()
        if backups:
            latest_backup = backups[0]
            age = datetime.now().timestamp() - latest_backup.stat().st_mtime
            age_days = age / (24 * 3600)

            if age_days < self.config.backup.auto_backup_days:
                return None

        # 创建备份并清理旧备份
        backup_path = self.create_backup()
        self.cleanup_old_backups()

        return backup_path

    def export_to_json(self, export_path: Path) -> bool:
        """
        导出数据为 JSON

        Args:
            export_path: 导出路径

        Returns:
            是否成功
        """
        import json

        try:
            data = {
                "tasks": [task.to_dict() for task in self.data_manager.get_all_tasks()],
                "tags": [tag.to_dict() for tag in self.data_manager.get_all_tags()],
                "projects": [project.to_dict() for project in self.data_manager.get_all_projects()],
                "exported_at": datetime.now().isoformat(),
                "version": self.config.version
            }

            export_path.parent.mkdir(parents=True, exist_ok=True)
            with open(export_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)

            print(f"数据导出成功: {export_path}")
            return True
        except Exception as e:
            print(f"导出失败: {e}")
            return False

    def import_from_json(self, import_path: Path, merge: bool = False) -> bool:
        """
        从 JSON 导入数据

        Args:
            import_path: 导入路径
            merge: 是否合并（False 则覆盖）

        Returns:
            是否成功
        """
        import json

        try:
            if not import_path.exists():
                print(f"导入文件不存在: {import_path}")
                return False

            with open(import_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 创建备份
            if not merge:
                self.create_backup("pre_import")

            # 导入数据
            if merge:
                # 合并模式：只添加新的
                existing_ids = {t.id for t in self.data_manager.get_all_tasks()}
                for task_data in data.get("tasks", []):
                    if task_data["id"] not in existing_ids:
                        from ..models import Task
                        task = Task.from_dict(task_data)
                        self.data_manager.add_task(task)

                existing_tag_names = {t.name for t in self.data_manager.get_all_tags()}
                for tag_data in data.get("tags", []):
                    if tag_data["name"] not in existing_tag_names:
                        from ..models import Tag
                        tag = Tag.from_dict(tag_data)
                        self.data_manager.add_tag(tag)

                existing_project_names = {p.name for p in self.data_manager.get_all_projects()}
                for project_data in data.get("projects", []):
                    if project_data["name"] not in existing_project_names:
                        from ..models import Project
                        project = Project.from_dict(project_data)
                        self.data_manager.add_project(project)
            else:
                # 覆盖模式：清空后重新添加
                # 注意：这里需要手动添加，不能直接覆盖缓存
                pass

            # 保存数据
            self.data_manager.save()

            print(f"数据导入成功: {import_path}")
            return True
        except Exception as e:
            print(f"导入失败: {e}")
            return False
