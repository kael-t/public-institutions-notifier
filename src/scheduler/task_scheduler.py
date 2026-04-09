"""
定时任务调度器 - 基于 APScheduler 的 Cron 定时任务封装
支持优雅停止、自定义执行时间
"""

import logging
import signal
import sys
from typing import Callable, Optional

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import settings

logger = logging.getLogger(__name__)


class TaskScheduler:
    """APScheduler 定时任务封装"""

    def __init__(
        self,
        task_func: Optional[Callable] = None,
        hour: int = None,
        minute: int = None,
    ):
        """
        初始化调度器

        Args:
            task_func: 要定时执行的函数
            hour: 执行小时（0-23），默认从配置读取
            minute: 执行分钟（0-59），默认从配置读取
        """
        self.hour = hour or settings.SCHEDULE_HOUR
        self.minute = minute or settings.SCHEDULE_MINUTE
        self.task_func = task_func
        self.scheduler: Optional[BlockingScheduler] = None

    def start(self, task_func: Callable = None):
        """
        启动阻塞式调度器（主线程阻塞直到停止）

        Args:
            task_func: 要执行的函数（可覆盖初始化时传入的）
        """
        func = task_func or self.task_func
        if not func:
            raise ValueError("必须提供要执行的任务函数")

        self.scheduler = BlockingScheduler()

        # 注册信号处理，支持 Ctrl+C 优雅停止
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        # 添加 Cron 定时任务
        self.scheduler.add_job(
            func,
            trigger=CronTrigger(
                hour=self.hour,
                minute=self.minute,
            ),
            id="monitor_task",
            name="政府公告监控任务",
            replace_existing=True,
        )

        logger.info(
            f"调度器已启动，将在每天 {self.hour:02d}:{self.minute:02d} 执行"
        )
        logger.info("按 Ctrl+C 可优雅停止")

        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            self.stop()

    def stop(self):
        """优雅关闭调度器"""
        if self.scheduler and self.scheduler.running:
            logger.info("正在关闭调度器...")
            self.scheduler.shutdown(wait=False)
            logger.info("调度器已关闭")

    def run_once(self, task_func: Callable = None):
        """
        立即执行一次任务（不启动调度器）

        Args:
            task_func: 要执行的函数
        """
        func = task_func or self.task_func
        if not func:
            raise ValueError("必须提供要执行的任务函数")
        logger.info("单次执行模式：立即运行任务")
        func()

    def _signal_handler(self, signum, frame):
        """信号处理函数"""
        logger.info(f"收到信号 {signum}，准备停止...")
        self.stop()
        sys.exit(0)
