"""
周期任务服务
"""
from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
from src.models import Task
from src.data import DataManager
from src.config import FREQUENCY_DAILY, FREQUENCY_WEEKLY, FREQUENCY_MONTHLY


class RecurringService:
    """周期任务服务"""

    def __init__(self, data_manager: DataManager):
        """
        初始化周期任务服务

        Args:
            data_manager: 数据管理器
        """
        self.data_manager = data_manager

    def process_recurring_tasks(self) -> List[Task]:
        """
        处理周期任务，生成新的实例

        Returns:
            新生成的任务列表
        """
        today = date.today()
        new_tasks = []
        all_tasks = self.data_manager.get_all_tasks()

        for task in all_tasks:
            if not task.is_recurring:
                continue

            recurring_config = task.recurring
            if not recurring_config:
                continue

            # 检查是否需要生成新任务
            next_run_str = recurring_config.get("next_run")
            if not next_run_str:
                continue

            try:
                next_run = datetime.strptime(next_run_str, "%Y-%m-%d").date()
            except Exception:
                continue

            # 如果今天到了或过了 next_run，生成新任务
            if next_run <= today:
                # 克隆任务
                new_task = task.clone()
                new_task.due_date = next_run.strftime("%Y-%m-%d")
                new_task.status = "pending"
                new_task.completed_at = None

                # 更新下一个运行时间
                new_next_run = self._calculate_next_run(recurring_config, next_run)
                recurring_config["next_run"] = new_next_run.strftime("%Y-%m-%d")

                # 更新原任务和添加新任务
                self.data_manager.update_task(task)
                new_task = self.data_manager.add_task(new_task)
                new_tasks.append(new_task)

        return new_tasks

    def _calculate_next_run(self, recurring_config: Dict[str, Any], base_date: date) -> date:
        """
        计算下一次运行时间

        Args:
            recurring_config: 周期配置
            base_date: 基准日期

        Returns:
            下一次运行日期
        """
        frequency = recurring_config.get("frequency", FREQUENCY_WEEKLY)
        interval = recurring_config.get("interval", 1)

        if frequency == FREQUENCY_DAILY:
            # 每日周期
            return base_date + timedelta(days=interval)

        elif frequency == FREQUENCY_WEEKLY:
            # 每周周期
            weekday = recurring_config.get("weekday")
            if weekday is not None:
                # 指定星期几
                current_weekday = base_date.weekday()
                days_until = (weekday - current_weekday) % 7
                if days_until == 0:
                    days_until = 7
                return base_date + timedelta(days=days_until + (interval - 1) * 7)
            else:
                return base_date + timedelta(weeks=interval)

        elif frequency == FREQUENCY_MONTHLY:
            # 每月周期
            month_day = recurring_config.get("month_day")
            if month_day is not None:
                # 指定每月几号
                try:
                    next_date = date(base_date.year, base_date.month + interval, month_day)
                except ValueError:
                    # 超出日期，调整到下个月最后一天
                    if base_date.month == 12:
                        next_date = date(base_date.year + 1, 1, month_day)
                    else:
                        next_date = date(base_date.year, base_date.month + interval + 1, month_day)
                return next_date
            else:
                # 同一天
                try:
                    next_date = date(base_date.year, base_date.month + interval, base_date.day)
                except ValueError:
                    # 处理月末情况
                    if base_date.month == 12:
                        next_date = date(base_date.year + 1, 1, base_date.day)
                    else:
                        next_date = date(base_date.year, base_date.month + interval + 1, base_date.day)
                return next_date

        return base_date + timedelta(days=1)

    def create_recurring_task(self, title: str, description: str, frequency: str,
                              interval: int = 1, weekday: Optional[int] = None,
                              month_day: Optional[int] = None, **kwargs) -> Task:
        """
        创建周期任务

        Args:
            title: 任务标题
            description: 任务描述
            frequency: 周期频率
            interval: 间隔
            weekday: 星期几 (0-6)
            month_day: 每月几号
            **kwargs: 其他任务参数

        Returns:
            创建的任务
        """
        # 计算第一次运行时间
        first_run = self._calculate_first_run(frequency, interval, weekday, month_day)

        recurring_config = {
            "frequency": frequency,
            "interval": interval,
            "weekday": weekday,
            "month_day": month_day,
            "next_run": first_run.strftime("%Y-%m-%d")
        }

        task_id = self.data_manager.next_task_id()
        task = Task(
            id=task_id,
            title=title,
            description=description,
            recurring=recurring_config,
            **kwargs
        )

        return self.data_manager.add_task(task)

    def _calculate_first_run(self, frequency: str, interval: int = 1,
                            weekday: Optional[int] = None,
                            month_day: Optional[int] = None) -> date:
        """计算第一次运行时间"""
        today = date.today()

        if frequency == FREQUENCY_DAILY:
            return today

        elif frequency == FREQUENCY_WEEKLY:
            if weekday is not None:
                current_weekday = today.weekday()
                days_until = (weekday - current_weekday) % 7
                return today + timedelta(days=days_until)
            return today

        elif frequency == FREQUENCY_MONTHLY:
            if month_day is not None:
                try:
                    first_day = date(today.year, today.month, month_day)
                    if first_day >= today:
                        return first_day
                    # 这个月的已经过了，下个月
                    if today.month == 12:
                        return date(today.year + 1, 1, month_day)
                    return date(today.year, today.month + 1, month_day)
                except ValueError:
                    # 处理无效日期
                    return today
            return today

        return today
