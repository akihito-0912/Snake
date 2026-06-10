"""
贪吃蛇类模块 (Snake)
负责: 郭智豪
功能: 实现贪吃蛇的移动、生长、碰撞检测等核心逻辑
"""

import pygame
from typing import List, Tuple, Optional
from config import GameConfig


class Snake:
    """
    贪吃蛇类，管理蛇的状态和行为
    
    Attributes:
        body: 蛇身坐标列表，每个元素为(x, y)元组
        direction: 当前移动方向 ('UP', 'DOWN', 'LEFT', 'RIGHT')
        next_direction: 下一帧将要执行的方向（防止快速反向输入）
        speed: 移动速度
        grow_pending: 待生长的节数
        
    Methods:
        move(): 移动蛇身
        grow(amount=1): 生长蛇身
        check_collision(grid_width, grid_height): 检测碰撞
        change_direction(new_direction): 改变移动方向
        get_head_position(): 获取蛇头位置
        reset(): 重置蛇状态
    """
    
    # 方向常量
    DIRECTION_UP = 'UP'
    DIRECTION_DOWN = 'DOWN'
    DIRECTION_LEFT = 'LEFT'
    DIRECTION_RIGHT = 'RIGHT'
    
    # 方向对应的坐标偏移
    DIRECTION_OFFSETS = {
        DIRECTION_UP: (0, -1),
        DIRECTION_DOWN: (0, 1),
        DIRECTION_LEFT: (-1, 0),
        DIRECTION_RIGHT: (1, 0)
    }
    
    # 相反方向映射（用于防止180度转向）
    OPPOSITE_DIRECTIONS = {
        DIRECTION_UP: DIRECTION_DOWN,
        DIRECTION_DOWN: DIRECTION_UP,
        DIRECTION_LEFT: DIRECTION_RIGHT,
        DIRECTION_RIGHT: DIRECTION_LEFT
    }
    
    def __init__(self, start_pos: Optional[Tuple[int, int]] = None):
        """
        初始化贪吃蛇
        
        Args:
            start_pos: 蛇头初始位置，默认为屏幕中心
        """
        if start_pos is None:
            start_pos = (GameConfig.GRID_WIDTH // 2, GameConfig.GRID_HEIGHT // 2)
        
        # 初始化蛇身（3节）
        self.body: List[Tuple[int, int]] = [
            start_pos,
            (start_pos[0] - 1, start_pos[1]),
            (start_pos[0] - 2, start_pos[1])
        ]
        
        self.direction = self.DIRECTION_RIGHT
        self.next_direction = self.DIRECTION_RIGHT
        self.speed = GameConfig.BASE_SPEED
        self.grow_pending = 0
        
        # 移动计时器（控制移动频率）
        self.move_timer = 0.0
        self.move_interval = 1.0 / self.speed
    
    def change_direction(self, new_direction: str) -> None:
        """
        改变蛇的移动方向
        
        Args:
            new_direction: 新方向 ('UP', 'DOWN', 'LEFT', 'RIGHT')
            
        Raises:
            ValueError: 当传入无效方向时
        """
        if new_direction not in self.DIRECTION_OFFSETS:
            raise ValueError(f"无效的方向: {new_direction}")
        
        # 防止180度转向（不能直接反向）
        if new_direction != self.OPPOSITE_DIRECTIONS.get(self.direction):
            self.next_direction = new_direction
    
    def move(self, delta_time: float) -> bool:
        """
        移动蛇身
        
        Args:
            delta_time: 距离上一帧的时间间隔（秒）
            
        Returns:
            bool: 是否成功移动
        """
        self.move_timer += delta_time
        
        # 检查是否到达移动间隔
        if self.move_timer < self.move_interval:
            return False
        
        self.move_timer -= self.move_interval
        
        # 应用下一个方向
        self.direction = self.next_direction
        
        # 计算新蛇头位置
        offset = self.DIRECTION_OFFSETS[self.direction]
        new_head = (self.body[0][0] + offset[0], self.body[0][1] + offset[1])
        
        # 插入新蛇头
        self.body.insert(0, new_head)
        
        # 如果没有待生长，移除尾部
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()
        
        return True
    
    def grow(self, amount: int = 1) -> None:
        """
        增加蛇身长度
        
        Args:
            amount: 生长节数，默认为1
        """
        self.grow_pending += amount
    
    def check_collision(self, grid_width: int, grid_height: int) -> bool:
        """
        检测碰撞（墙壁或自身）
        
        Args:
            grid_width: 网格宽度
            grid_height: 网格高度
            
        Returns:
            bool: 是否发生碰撞
        """
        head = self.body[0]
        
        # 检测墙壁碰撞
        if head[0] < 0 or head[0] >= grid_width or head[1] < 0 or head[1] >= grid_height:
            return True
        
        # 检测自身碰撞（蛇头与身体其他部分）
        if head in self.body[1:]:
            return True
        
        return False
    
    def get_head_position(self) -> Tuple[int, int]:
        """
        获取蛇头当前位置
        
        Returns:
            Tuple[int, int]: 蛇头坐标 (x, y)
        """
        return self.body[0]
    
    def get_length(self) -> int:
        """
        获取蛇身长度
        
        Returns:
            int: 蛇身节数
        """
        return len(self.body)
    
    def set_speed(self, speed: int) -> None:
        """
        设置移动速度
        
        Args:
            speed: 新速度值
        """
        self.speed = max(1, min(speed, GameConfig.MAX_SPEED))
        self.move_interval = 1.0 / self.speed
    
    def reset(self, start_pos: Optional[Tuple[int, int]] = None) -> None:
        """
        重置蛇状态
        
        Args:
            start_pos: 新的起始位置
        """
        if start_pos is None:
            start_pos = (GameConfig.GRID_WIDTH // 2, GameConfig.GRID_HEIGHT // 2)
        
        self.body = [
            start_pos,
            (start_pos[0] - 1, start_pos[1]),
            (start_pos[0] - 2, start_pos[1])
        ]
        self.direction = self.DIRECTION_RIGHT
        self.next_direction = self.DIRECTION_RIGHT
        self.speed = GameConfig.BASE_SPEED
        self.move_interval = 1.0 / self.speed
        self.grow_pending = 0
        self.move_timer = 0.0
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        在屏幕上绘制蛇
        
        Args:
            screen: Pygame屏幕对象
        """
        cell_size = GameConfig.CELL_SIZE
        
        for i, segment in enumerate(self.body):
            rect = pygame.Rect(
                segment[0] * cell_size,
                segment[1] * cell_size,
                cell_size - 1,  # 留1像素间隙形成网格效果
                cell_size - 1
            )
            
            if i == 0:
                # 蛇头使用深色
                color = GameConfig.COLOR_SNAKE_HEAD
                # 绘制蛇头为圆角矩形
                pygame.draw.rect(screen, color, rect, border_radius=4)
                # 绘制眼睛
                self._draw_eyes(screen, segment, cell_size)
            else:
                # 蛇身使用渐变色
                gradient = max(0.5, 1.0 - (i / len(self.body)) * 0.5)
                color = tuple(int(c * gradient) for c in GameConfig.COLOR_SNAKE_BODY)
                pygame.draw.rect(screen, color, rect, border_radius=2)
    
    def _draw_eyes(self, screen: pygame.Surface, head: Tuple[int, int], 
                   cell_size: int) -> None:
        """
        绘制蛇头眼睛
        
        Args:
            screen: Pygame屏幕对象
            head: 蛇头坐标
            cell_size: 单元格大小
        """
        eye_size = cell_size // 5
        offset = cell_size // 3
        center_x = head[0] * cell_size + cell_size // 2
        center_y = head[1] * cell_size + cell_size // 2
        
        # 根据方向调整眼睛位置
        if self.direction == self.DIRECTION_RIGHT:
            eye1 = (center_x + offset, center_y - offset)
            eye2 = (center_x + offset, center_y + offset)
        elif self.direction == self.DIRECTION_LEFT:
            eye1 = (center_x - offset, center_y - offset)
            eye2 = (center_x - offset, center_y + offset)
        elif self.direction == self.DIRECTION_UP:
            eye1 = (center_x - offset, center_y - offset)
            eye2 = (center_x + offset, center_y - offset)
        else:  # DOWN
            eye1 = (center_x - offset, center_y + offset)
            eye2 = (center_x + offset, center_y + offset)
        
        # 绘制白色眼球
        pygame.draw.circle(screen, (255, 255, 255), eye1, eye_size)
        pygame.draw.circle(screen, (255, 255, 255), eye2, eye_size)
        # 绘制黑色瞳孔
        pygame.draw.circle(screen, (0, 0, 0), eye1, eye_size // 2)
        pygame.draw.circle(screen, (0, 0, 0), eye2, eye_size // 2)
