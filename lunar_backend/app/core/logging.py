# app/core/logging_config.py
import logging
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
import json
from datetime import datetime

from app.core.setting import settings

def setup_logging():
    """配置日志系统"""
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)

    log_filename = log_dir / f'lunar_{datetime.now().strftime("%Y%m%d")}.log'
    error_filename = log_dir / f'errors_{datetime.now().strftime("%Y%m%d")}.log'
    
    # 创建日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.set_name("lunar_console")
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    
    # 文件处理器
    file_handler = RotatingFileHandler(
        log_filename,
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    file_handler.set_name("lunar_file")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    
    # 错误文件处理器
    error_handler = RotatingFileHandler(
        error_filename,
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=3
    )
    error_handler.set_name("lunar_error")
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    
    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    existing_handler_names = {handler.get_name() for handler in root_logger.handlers}
    if console_handler.get_name() not in existing_handler_names:
        root_logger.addHandler(console_handler)
    if file_handler.get_name() not in existing_handler_names:
        root_logger.addHandler(file_handler)
    if error_handler.get_name() not in existing_handler_names:
        root_logger.addHandler(error_handler)
    
    # 设置第三方库的日志级别
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("celery").setLevel(logging.INFO)
    
    return root_logger

class JSONFormatter(logging.Formatter):
    """JSON格式的日志格式化器"""
    
    def format(self, record):
        log_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_record)