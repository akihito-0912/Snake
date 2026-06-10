"""
游戏配置文件
负责管理游戏的全局配置参数和常量设置
"""

import json
import os
from typing import Dict, Any


class GameConfig:
    """游戏配置类，管理所有游戏参数和设置"""
    
    # 屏幕设置
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    CELL_SIZE = 20
    GRID_WIDTH = SCREEN_WIDTH // CELL_SIZE
    GRID_HEIGHT = SCREEN_HEIGHT // CELL_SIZE
    
    # 颜色定义 (RGB)
    COLOR_BACKGROUND = (15, 23, 42)      # 深蓝黑色背景
    COLOR_SNAKE_HEAD = (37, 99, 235)     # 蛇头 - 蓝色
    COLOR_SNAKE_BODY = (59, 130, 246)    # 蛇身 - 浅蓝色
    COLOR_FOOD = (249, 115, 22)          # 食物 - 橙色
    COLOR_FOOD_SPECIAL = (234, 76, 94)   # 特殊食物 - 红色
    COLOR_GRID = (30, 41, 59)            # 网格线
    COLOR_TEXT = (248, 250, 252)         # 文字 - 白色
    COLOR_SCORE = (249, 115, 22)         # 分数 - 橙色
    
    # 游戏速度设置
    FPS = 60
    BASE_SPEED = 8  # 基础移动速度（格/秒）
    SPEED_INCREMENT = 1  # 每升一级增加的速度
    MAX_SPEED = 20
    
    # 难度设置
    DIFFICULTIES = {
        'easy': {'speed': 6, 'bonus': 1},
        'normal': {'speed': 10, 'bonus': 2},
        'hard': {'speed': 15, 'bonus': 3}
    }
    
    # 分数设置
    BASE_SCORE = 10
    SPECIAL_FOOD_CHANCE = 0.15  # 特殊食物出现概率
    SPECIAL_FOOD_MULTIPLIER = 3
    
    # 数据库设置
    DB_NAME = 'snake_game.db'
    HIGH_SCORE_LIMIT = 10  # 最高分记录数量限制
    
    # 文件路径
    CONFIG_FILE = 'game_settings.json'
    LOG_FILE = 'game.log'
    
    def __init__(self):
        """初始化配置，尝试从文件加载用户设置"""
        self.settings = self._load_settings()
        self.current_difficulty = self.settings.get('difficulty', 'normal')
        self.sound_enabled = self.settings.get('sound_enabled', True)
        self.show_grid = self.settings.get('show_grid', True)
    
    def _load_settings(self) -> Dict[str, Any]:
        """从JSON文件加载用户设置"""
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"[警告] 加载配置文件失败: {e}，使用默认设置")
                return {}
        return {}
    
    def save_settings(self) -> None:
        """保存当前设置到JSON文件"""
        settings = {
            'difficulty': self.current_difficulty,
            'sound_enabled': self.sound_enabled,
            'show_grid': self.show_grid
        }
        try:
            with open(self.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"[警告] 保存配置文件失败: {e}")
    
    def get_speed(self) -> int:
        """获取当前难度对应的速度"""
        return self.DIFFICULTIES.get(self.current_difficulty, 
                                     self.DIFFICULTIES['normal'])['speed']
    
    def get_bonus(self) -> int:
        """获取当前难度对应的奖励倍数"""
        return self.DIFFICULTIES.get(self.current_difficulty,
                                     self.DIFFICULTIES['normal'])['bonus']
    
    def set_difficulty(self, difficulty: str) -> None:
        """设置游戏难度"""
        if difficulty in self.DIFFICULTIES:
            self.current_difficulty = difficulty
            self.save_settings()
        else:
            raise ValueError(f"无效的难度设置: {difficulty}，可选: {list(self.DIFFICULTIES.keys())}")
