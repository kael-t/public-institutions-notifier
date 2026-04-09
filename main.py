"""
政府网站公告爬取与通知服务 - 主入口
支持两种运行模式：
  - once:     单次执行（调试用）
  - schedule: 定时循环执行（生产用）
"""

import argparse
import logging
import sys

from src.services.monitor_service import MonitorService
from src.scheduler.task_scheduler import TaskScheduler


def setup_logging():
    """配置日志格式"""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def main():
    parser = argparse.ArgumentParser(
        description="政府网站公告爬取与通知服务",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 单次执行（调试）
  python main.py --mode once

  # 定时执行，每天 9:00
  python main.py --mode schedule

  # 自定义时间，每天 10:30
  python main.py --mode schedule --hour 10 --minute 30
        """,
    )
    parser.add_argument(
        "--mode",
        choices=["once", "schedule"],
        default="once",
        help="运行模式：once=单次执行, schedule=定时循环 (默认: once)",
    )
    parser.add_argument(
        "--hour",
        type=int,
        default=None,
        help="定时任务小时 (0-23)，默认从 .env 读取",
    )
    parser.add_argument(
        "--minute",
        type=int,
        default=None,
        help="定时任务分钟 (0-59)，默认从 .env 读取",
    )

    args = parser.parse_args()
    setup_logging()

    logger = logging.getLogger(__name__)
    logger.info(f"启动模式: {args.mode}")

    # 初始化核心服务
    monitor = MonitorService()

    if args.mode == "once":
        # 单次执行模式
        scheduler = TaskScheduler()
        scheduler.run_once(task_func=monitor.run)
    elif args.mode == "schedule":
        # 定时调度模式
        scheduler = TaskScheduler(
            hour=args.hour,
            minute=args.minute,
        )
        scheduler.start(task_func=monitor.run)


if __name__ == "__main__":
    main()
