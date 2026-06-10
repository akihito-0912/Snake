"""
食物类模块 (Food)
负责: 吴方州
功能: 实现食物的随机生成、特殊食物类型、被吃检测等逻辑
"""

import random
import pygame
from typing import Tuple, List, Optional
from config import GameConfig


class Food:
    """
    食物类，管理食物的生成、类型和渲染
    
    Attributes:
        position: 食物坐标 (x, y)
        is_special: 是否为特殊食物
        value: 食物分值
        timer: 特殊食物倒计时
        
    Methods:
        generate(snake_body): 在网格上生成新食物
        check_eaten(head_pos): 检测是否被蛇吃到
        update(delta_time): 更新特殊食物状态
        draw(screen): 绘制食物
    """
    
    def __init__(self):
        """初始化食物状态"""
        self.position: Optional[Tuple[int, int]] = None
        self.is_special: bool = False
        self.value: int = GameConfig.BASE_SCORE
        self.timer: float = 0.0
        self.max_timer: float = 8.0  # 特殊食物存在时间（秒）
        self.pulse_timer: float = 0.0  # 脉冲动画计时器
        self._grid_positions: List[Tuple[int, int]] = []
        self._init_grid_positions()
    
    def _init_grid_positions(self) -> None:
        """预生成所有网格位置，用于快速随机选择"""
        self._grid_positions = [
            (x, y)
            for x in range(GameConfig.GRID_WIDTH)
            for y in range(GameConfig.GRID_HEIGHT)
        ]
    
    def generate(self, snake_body: List[Tuple[int, int]]) -> Tuple[int, int]:
        """
        在网格上生成新食物，确保不与蛇身重叠
        
        Args:
            snake_body: 蛇身坐标列表
            
        Returns:
            Tuple[int, int]: 生成的食物坐标
            
        Raises:
            RuntimeError: 当网格被完全占满时
        """
        # 获取可用位置（排除蛇身）
        occupied = set(snake_body)
        available = [pos for pos in self._grid_positions if pos not in occupied]
        
        if not available:
            raise RuntimeError("网格已被完全占满，无法生成食物")
        
        # 随机选择位置
        self.position = random.choice(available)
        
        # 随机决定是否生成特殊食物
        self.is_special = random.random() < GameConfig.SPECIAL_FOOD_CHANCE
        
        # 设置分值
        if self.is_special:
            self.value = GameConfig.BASE_SCORE * GameConfig.SPECIAL_FOOD_MULTIPLIER
            self.timer = self.max_timer
        else:
            self.value = GameConfig.BASE_SCORE
            self.timer = 0.0
        
        self.pulse_timer = 0.0
        return self.position
    
    def check_eaten(self, head_pos: Tuple[int, int]) -> bool:
        """
        检测蛇头是否吃到食物
        
        Args:
            head_pos: 蛇头坐标
            
        Returns:
            bool: 是否被吃到
        """
        if self.position is None:
            return False
        return head_pos == self.position
    
    def update(self, delta_time: float) -> bool:
        """
        更新食物状态（特殊食物倒计时）
        
        Args:
            delta_time: 时间间隔（秒）
            
        Returns:
            bool: 特殊食物是否已过期
        """
        self.pulse_timer += delta_time
        
        if self.is_special and self.timer > 0:
            self.timer -= delta_time
            if self.timer <= 0:
                # 特殊食物过期，变为普通食物
                self.is_special = False
                self.value = GameConfig.BASE_SCORE
                self.timer = 0.0
                return True
        return False
    
    def get_value(self, difficulty_bonus: int = 1) -> int:
        """
        获取食物当前分值（含难度加成）
        
        Args:
            difficulty_bonus: 难度奖励倍数
            
        Returns:
            int: 最终分值
        """
        return self.value * difficulty_bonus
    
    def get_remaining_time(self) -> float:
        """
        获取特殊食物剩余时间
        
        Returns:
            float: 剩余秒数，非特殊食物返回0
        """
        return max(0.0, self.timer) if self.is_special else 0.0
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        在屏幕上绘制食物
        
        Args:
            screen: Pygame屏幕对象
        """
        if self.position is None:
            return
        
        cell_size = GameConfig.CELL_SIZE
        x = self.position[0] * cell_size
        y = self.position[1] * cell_size
        
        if self.is_special:
            # 特殊食物：带脉冲动画效果
            pulse = abs((self.pulse_timer * 3) % 2 - 1)  # 0~1 脉冲
            size_offset = int(pulse * 4)
            
            # 外圈光晕
            glow_rect = pygame.Rect(
                x - size_offset, y - size_offset,
                cell_size + size_offset * 2, cell_size + size_offset * 2
            )
            glow_color = (
                int(GameConfig.COLOR_FOOD_SPECIAL[0] * 0.5),
                int(GameConfig.COLOR_FOOD_SPECIAL[1] * 0.5),
                int(GameConfig.COLOR_FOOD_SPECIAL[2] * 0.5)
            )
            pygame.draw.rect(screen, glow_color, glow_rect, border_radius=6)
            
            # 主体
            rect = pygame.Rect(x, y, cell_size - 1, cell_size - 1)
            pygame.draw.rect(screen, GameConfig.COLOR_FOOD_SPECIAL, rect, border_radius=4)
            
            # 绘制星星标记
            self._draw_star(screen, x + cell_size // 2, y + cell_size // 2, cell_size // 4)
            
            # 倒计时条
            if self.timer > 0:
                bar_width = cell_size * (self.timer / self.max_timer)
                bar_rect = pygame.Rect(x, y - 6, int(bar_width), 3)
                pygame.draw.rect(screen, (255, 255, 0), bar_rect)
        else:
            # 普通食物
            rect = pygame.Rect(x, y, cell_size - 1, cell_size - 1)
            pygame.draw.rect(screen, GameConfig.COLOR_FOOD, rect, border_radius=3)
            
            # 高光效果
            highlight = pygame.Rect(x + 2, y + 2, cell_size // 3, cell_size // 3)
            pygame.draw.rect(screen, (255, 200, 150), highlight, border_radius=1)
    
    def _draw_star(self, screen: pygame.Surface, cx: int, cy: int, radius: int) -> None:
        """
        绘制星星标记
        
        Args:
            screen: Pygame屏幕对象
            cx, cy: 中心坐标
            radius: 半径
        """
        color = (255, 255, 255)
        points = []
        for i in range(10):
            angle = i * 3.14159 / 5 - 3.14159 / 2
            r = radius if i % 2 == 0 else radius // 2
            px = cx + int(r * 0.8 * (1 if i % 2 == 0 else 0.5) * (1 if i % 2 == 0 else 0.5))
            # 简化为绘制小圆点
        pygame.draw.circle(screen, color, (cx, cy), radius // 2)
    
    def reset(self) -> None:
        """重置食物状态"""
        self.position = None
        self.is_special = False
        self.value = GameConfig.BASE_SCORE
        self.timer = 0.0
        self.pulse_timer = 0.0


class FoodManager:
    """
    食物管理器，管理多个食物对象
    
    支持扩展为同时存在多个食物的高级模式
    """
    
    def __init__(self):
        """初始化食物管理器"""
        self.foods: List[Food] = [Food()]
    
    def generate(self, snake_body: List[Tuple[int, int]]) -> None:
        """生成食物"""
        for food in self.foods:
            if food.position is None:
                food.generate(snake_body)
    
    def check_eaten(self, head_pos: Tuple[int, int]) -> Optional[Food]:
        """
        检测是否有食物被吃到
        
        Returns:
            Optional[Food]: 被吃到的食物对象，没有则返回None
        """
        for food in self.foods:
            if food.check_eaten(head_pos):
                eaten_food = food
                food.reset()
                return eaten_food
        return None
    
    def update(self, delta_time: float) -> None:
        """更新所有食物状态"""
        for food in self.foods:
            food.update(delta_time)
    
    def draw(self, screen: pygame.Surface) -> None:
        """绘制所有食物"""
        for food in self.foods:
            food.draw(screen)
    
    def reset(self) -> None:
        """重置所有食物"""
        for food in self.foods:
            food.reset()
