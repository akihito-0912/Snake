"""
工具函数模块 (Utils)
负责: 肖哲轩
功能: 实现异常处理、日志记录、辅助工具函数
"""

import os
import sys
import logging
import traceback
import functools
from typing import Callable, Any, Optional
from datetime import datetime
from config import GameConfig


# 配置日志记录器
def setup_logging(log_file: Optional[str] = None) -> logging.Logger:
    """
    配置并获取游戏日志记录器
    
    Args:
        log_file: 日志文件路径，默认使用配置中的路径
        
    Returns:
        logging.Logger: 配置好的日志记录器
    """
    log_file = log_file or GameConfig.LOG_FILE
    
    # 创建日志记录器
    logger = logging.getLogger('snake_game')
    logger.setLevel(logging.DEBUG)
    
    # 避免重复添加处理器
    if logger.handlers:
        return logger
    
    # 文件处理器
    file_handler = logging.FileHandler(log_file, encoding='utf-8', mode='a')
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_format)
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter('[%(levelname)s] %(message)s')
    console_handler.setFormatter(console_format)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


# 全局日志记录器实例
logger = setup_logging()


class GameException(Exception):
    """游戏自定义异常基类"""
    pass


class ResourceLoadError(GameException):
    """资源加载异常"""
    pass


class ConfigError(GameException):
    """配置错误异常"""
    pass


class StateError(GameException):
    """游戏状态异常"""
    pass


def log_exception(exc: Exception, context: str = "") -> None:
    """
    记录异常信息到日志
    
    Args:
        exc: 异常对象
        context: 异常发生上下文描述
    """
    error_msg = f"异常发生"
    if context:
        error_msg += f" [{context}]"
    error_msg += f": {type(exc).__name__}: {str(exc)}"
    
    logger.error(error_msg)
    logger.error(traceback.format_exc())


def safe_execute(func: Callable, *args, default_return: Any = None,
                 error_msg: str = "", **kwargs) -> Any:
    """
    安全执行函数，捕获异常并记录
    
    Args:
        func: 要执行的函数
        args: 位置参数
        default_return: 异常时的默认返回值
        error_msg: 错误描述
        kwargs: 关键字参数
        
    Returns:
        Any: 函数返回值或默认值
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        context = error_msg or func.__name__
        log_exception(e, context)
        return default_return


def exception_handler(default_return: Any = None, 
                      log_context: str = "") -> Callable:
    """
    异常处理装饰器
    
    Args:
        default_return: 异常时的默认返回值
        log_context: 日志上下文描述
        
    Returns:
        Callable: 装饰器函数
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                context = log_context or func.__name__
                log_exception(e, context)
                return default_return
        return wrapper
    return decorator


def timer_decorator(func: Callable) -> Callable:
    """
    函数执行时间计时装饰器
    
    Args:
        func: 被装饰的函数
        
    Returns:
        Callable: 包装后的函数
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = datetime.now()
        result = func(*args, **kwargs)
        elapsed = (datetime.now() - start).total_seconds()
        logger.debug(f"函数 {func.__name__} 执行耗时: {elapsed:.4f}秒")
        return result
    return wrapper


def ensure_directory(path: str) -> bool:
    """
    确保目录存在，不存在则创建
    
    Args:
        path: 目录路径
        
    Returns:
        bool: 是否成功
    """
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except OSError as e:
        logger.error(f"创建目录失败 {path}: {e}")
        return False


def format_time(seconds: int) -> str:
    """
    将秒数格式化为易读的时间字符串
    
    Args:
        seconds: 秒数
        
    Returns:
        str: 格式化后的时间字符串，如 "02:35"
    """
    minutes, secs = divmod(max(0, seconds), 60)
    hours, minutes = divmod(minutes, 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def format_score(score: int) -> str:
    """
    格式化分数显示（添加千位分隔符）
    
    Args:
        score: 分数
        
    Returns:
        str: 格式化后的分数字符串
    """
    return f"{score:,}"


def clamp_value(value: int, min_val: int, max_val: int) -> int:
    """
    将数值限制在指定范围内
    
    Args:
        value: 原始值
        min_val: 最小值
        max_val: 最大值
        
    Returns:
        int: 限制后的值
    """
    return max(min_val, min(value, max_val))


def lerp_color(color1: tuple, color2: tuple, t: float) -> tuple:
    """
    线性插值计算中间颜色
    
    Args:
        color1: 起始颜色 (r, g, b)
        color2: 结束颜色 (r, g, b)
        t: 插值因子 0.0~1.0
        
    Returns:
        tuple: 插值后的颜色
    """
    t = max(0.0, min(1.0, t))
    return tuple(
        int(c1 + (c2 - c1) * t)
        for c1, c2 in zip(color1, color2)
    )


def get_system_info() -> dict:
    """
    获取系统信息（用于调试）
    
    Returns:
        dict: 系统信息字典
    """
    import platform
    return {
        'platform': platform.platform(),
        'python_version': platform.python_version(),
        'processor': platform.processor(),
        'machine': platform.machine(),
        'timestamp': datetime.now().isoformat()
    }


class FPSCounter:
    """
    FPS计数器，用于监控游戏帧率
    """
    
    def __init__(self, update_interval: float = 0.5):
        """
        初始化FPS计数器
        
        Args:
            update_interval: FPS更新间隔（秒）
        """
        self.update_interval = update_interval
        self.frame_count = 0
        self.fps = 0.0
        self.timer = 0.0
    
    def update(self, delta_time: float) -> None:
        """
        更新FPS计数
        
        Args:
            delta_time: 时间间隔
        """
        self.frame_count += 1
        self.timer += delta_time
        
        if self.timer >= self.update_interval:
            self.fps = self.frame_count / self.timer
            self.frame_count = 0
            self.timer = 0.0
    
    def get_fps(self) -> float:
        """
        获取当前FPS
        
        Returns:
            float: 当前帧率
        """
        return self.fps
    
    def reset(self) -> None:
        """重置计数器"""
        self.frame_count = 0
        self.fps = 0.0
        self.timer = 0.0


# 便捷函数：打印游戏启动信息
def print_game_banner() -> None:
    """打印游戏启动横幅"""
    banner = """
    ╔═══════════════════════════════════════╗
    ║         贪吃蛇游戏 Snake Game          ║
    ║                                       ║
    ║  团队成员: 郭智豪 吴方州 刘恒毅        ║
    ║           王裕 肖哲轩                 ║
    ╚═══════════════════════════════════════╝
    """
    print(banner)
    logger.info("游戏启动")
