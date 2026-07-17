
import os
import sys
from loguru import logger
from common.config_manager import config


class Logger:
    """
    日志管理类：负责配置和管理项目日志
    注意：每个测试用例应该使用独立的日志实例，避免并行执行时日志混乱
    """

    def __init__(self, name=None):
        log_config = config.get_log_config()
        log_level = log_config.get('level', 'INFO')
        log_dir = log_config.get('file_path', './logs')
        log_file_name = log_config.get('file_name', 'test_{time:YYYY-MM-DD}.log')

        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        log_file = os.path.join(log_dir, log_file_name)

        logger.remove()

        logger.add(
            sys.stdout,
            level=log_level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            colorize=True
        )

        logger.add(
            log_file,
            level=log_level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation="00:00",
            retention="7 days",
            encoding="utf-8",
            enqueue=True
        )

        self.logger = logger.bind(name=name) if name else logger

    def debug(self, message):
        self.logger.debug(message)

    def info(self, message):
        self.logger.info(message)

    def warning(self, message):
        self.logger.warning(message)

    def error(self, message):
        self.logger.error(message)

    def critical(self, message):
        self.logger.critical(message)


default_logger = Logger()


def get_logger(name=None):
    return Logger(name) if name else default_logger
