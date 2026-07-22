# utils/logger.py
"""日志管理工具"""

import logging
import os
from datetime import datetime


class Logger:
    """日志管理器"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._setup_logger()
        return cls._instance

    def _setup_logger(self):
        """设置日志器"""
        # 创建logs目录
        log_dir = "reports/logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # 日志文件名（按日期）
        log_file = os.path.join(log_dir, f"test_{datetime.now().strftime('%Y%m%d')}.log")

        # 创建logger
        self.logger = logging.getLogger("AppiumTest")
        self.logger.setLevel(logging.DEBUG)

        # 清除已有的处理器
        self.logger.handlers.clear()

        # 文件处理器（记录所有日志）
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)

        # 控制台处理器（只记录INFO及以上）
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # 设置格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)

        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)

    def get_logger(self):
        return self.logger


# 全局日志实例
log = Logger().get_logger()