"""
游戏主控模块 (Game)
负责: 郭智豪
功能: 实现游戏主循环、状态管理、核心游戏逻辑整合
"""

import pygame
import sys
import time
from typing import Optional
from config import GameConfig
from snake import Snake
from food import FoodManager
from database import get_database, close_database
from ui import UIManager, GameState
from utils import (
    logger, exception_handler, FPSCounter, 
    format_time, print_game_banner
)


class Game:
    """
    游戏主类，管理整个游戏生命周期
    
    Attributes:
        screen: Pygame屏幕对象
        clock: 游戏时钟
        snake: 蛇对象
        food_manager: 食物管理器
        ui_manager: UI管理器
        database: 数据库管理器
        
    Methods:
        run(): 启动游戏主循环
        handle_events(): 处理输入事件
        update(): 更新游戏逻辑
        render(): 渲染游戏画面
        reset_game(): 重置游戏状态
    """
    
    def __init__(self):
        """初始化游戏"""
        print_game_banner()
        
        # 初始化Pygame
        pygame.init()
        pygame.display.set_caption("贪吃蛇游戏 - Snake Game")
        
        # 创建游戏窗口
        self.screen = pygame.display.set_mode(
            (GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT)
        )
        self.clock = pygame.time.Clock()
        
        # 游戏对象
        self.snake: Optional[Snake] = None
        self.food_manager = FoodManager()
        self.ui_manager = UIManager(self.screen)
        self.database = get_database()
        
        # 游戏状态
        self.score = 0
        self.level = 1
        self.game_time = 0
        self.play_start_time = 0
        self.is_running = True
        self.is_game_over = False
        
        # 等级系统
        self.score_for_next_level = 100
        self.level_score_increment = 50
        
        # FPS监控
        self.fps_counter = FPSCounter()
        
        # 配置
        self.config = GameConfig()
        
        # 玩家名称
        self.player_name = "Player"
        
        # 追踪上一帧的UI状态，用于检测状态切换
        self._last_ui_state = self.ui_manager.get_state()
        
        logger.info("游戏初始化完成")
    
    def run(self) -> None:
        """启动游戏主循环"""
        logger.info("游戏主循环启动")
        
        while self.is_running:
            delta_time = self.clock.tick(GameConfig.FPS) / 1000.0
            self.fps_counter.update(delta_time)
            
            # 处理事件
            self._handle_events()
            
            # 更新游戏逻辑
            self._update(delta_time)
            
            # 渲染画面
            self._render()
            
            # 更新显示
            pygame.display.flip()
        
        # 清理资源
        self._cleanup()
    
    def _handle_events(self) -> None:
        """处理输入事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                return
            
            # UI事件处理
            if self.ui_manager.get_state() != GameState.PLAYING:
                self.ui_manager.handle_event(event)
                continue
            
            # 游戏进行中的键盘控制
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
    
    def _handle_keydown(self, key: int) -> None:
        """
        处理键盘按键
        
        Args:
            key: 按键代码
        """
        # 方向控制
        if key == pygame.K_UP or key == pygame.K_w:
            self.snake.change_direction(Snake.DIRECTION_UP)
        elif key == pygame.K_DOWN or key == pygame.K_s:
            self.snake.change_direction(Snake.DIRECTION_DOWN)
        elif key == pygame.K_LEFT or key == pygame.K_a:
            self.snake.change_direction(Snake.DIRECTION_LEFT)
        elif key == pygame.K_RIGHT or key == pygame.K_d:
            self.snake.change_direction(Snake.DIRECTION_RIGHT)
        
        # 暂停
        elif key == pygame.K_ESCAPE or key == pygame.K_SPACE:
            self.ui_manager.set_state(GameState.PAUSED)
            logger.info("游戏暂停")
    
    def _update(self, delta_time: float) -> None:
        """
        更新游戏逻辑
        
        Args:
            delta_time: 时间间隔（秒）
        """
        # 更新UI动画
        self.ui_manager.update(delta_time)
        
        current_state = self.ui_manager.get_state()
        
        # 检测是否从其他状态切换到PLAYING（如点击"开始游戏"或"再来一局"）
        if current_state == GameState.PLAYING and self._last_ui_state != GameState.PLAYING:
            self.reset_game()
            self._last_ui_state = current_state
            return
        
        # 更新上一帧状态记录
        self._last_ui_state = current_state
        
        # 非游戏进行状态不更新游戏逻辑
        if current_state != GameState.PLAYING:
            return
        
        # 更新游戏时间
        self.game_time = int(time.time() - self.play_start_time)
        
        # 更新蛇的位置
        moved = self.snake.move(delta_time)
        
        if moved:
            # 检测碰撞
            if self.snake.check_collision(GameConfig.GRID_WIDTH, GameConfig.GRID_HEIGHT):
                self._game_over()
                return
            
            # 检测是否吃到食物
            eaten_food = self.food_manager.check_eaten(self.snake.get_head_position())
            if eaten_food:
                # 增加分数
                bonus = self.config.get_bonus()
                points = eaten_food.get_value(bonus)
                self.score += points
                
                # 蛇生长
                grow_amount = 2 if eaten_food.is_special else 1
                self.snake.grow(grow_amount)
                
                # 生成新食物
                self.food_manager.generate(self.snake.body)
                
                # 检查升级
                self._check_level_up()
                
                logger.debug(f"吃到食物，获得 {points} 分，当前分数: {self.score}")
        
        # 更新食物状态
        self.food_manager.update(delta_time)
    
    def _check_level_up(self) -> None:
        """检查是否满足升级条件"""
        if self.score >= self.score_for_next_level:
            self.level += 1
            self.score_for_next_level += self.level_score_increment
            
            # 增加蛇的速度
            new_speed = self.snake.speed + GameConfig.SPEED_INCREMENT
            self.snake.set_speed(min(new_speed, GameConfig.MAX_SPEED))
            
            logger.info(f"升级！当前等级: {self.level}, 速度: {self.snake.speed}")
    
    def _render(self) -> None:
        """渲染游戏画面"""
        state = self.ui_manager.get_state()
        
        if state == GameState.MENU:
            self.ui_manager.draw()
        
        elif state == GameState.PLAYING:
            self._draw_game()
            snake_len = self.snake.get_length() if self.snake else 3
            self.ui_manager.draw(
                self.score, self.level, self.game_time, snake_len
            )
        
        elif state == GameState.PAUSED:
            self._draw_game()
            self.ui_manager.draw()
        
        elif state == GameState.GAME_OVER:
            self._draw_game()
            self.ui_manager.draw(self.score, self.level, self.game_time)
        
        elif state in (GameState.SETTINGS, GameState.HIGH_SCORES):
            self.ui_manager.draw()
    
    def _draw_game(self) -> None:
        """绘制游戏场景"""
        # 背景
        self.screen.fill(GameConfig.COLOR_BACKGROUND)
        
        # 绘制网格
        if self.config.show_grid:
            self._draw_grid()
        
        # 绘制食物
        self.food_manager.draw(self.screen)
        
        # 绘制蛇
        if self.snake:
            self.snake.draw(self.screen)
    
    def _draw_grid(self) -> None:
        """绘制背景网格"""
        cell_size = GameConfig.CELL_SIZE
        color = GameConfig.COLOR_GRID
        
        for x in range(0, GameConfig.SCREEN_WIDTH, cell_size):
            pygame.draw.line(
                self.screen, color,
                (x, 0), (x, GameConfig.SCREEN_HEIGHT)
            )
        
        for y in range(0, GameConfig.SCREEN_HEIGHT, cell_size):
            pygame.draw.line(
                self.screen, color,
                (0, y), (GameConfig.SCREEN_WIDTH, y)
            )
    
    def _game_over(self) -> None:
        """处理游戏结束"""
        self.is_game_over = True
        self.ui_manager.set_state(GameState.GAME_OVER)
        
        # 保存分数到数据库
        try:
            self.database.save_score(
                player_name=self.player_name,
                score=self.score,
                level=self.level,
                difficulty=self.config.current_difficulty,
                snake_length=self.snake.get_length(),
                play_time=self.game_time
            )
            logger.info(f"游戏结束，分数已保存: {self.score}")
        except Exception as e:
            logger.error(f"保存分数失败: {e}")
        
        # 更新排行榜数据
        try:
            scores = self.database.get_high_scores(limit=10)
            self.ui_manager.set_high_scores(scores)
        except Exception as e:
            logger.error(f"获取排行榜失败: {e}")
    
    def reset_game(self) -> None:
        """重置游戏状态，开始新游戏"""
        # 应用当前选择的难度
        difficulty = self.ui_manager.get_selected_difficulty()
        self.config.set_difficulty(difficulty)
        
        # 重置游戏对象
        self.snake = Snake()
        self.food_manager.reset()
        self.food_manager.generate(self.snake.body)
        
        # 重置游戏状态
        self.score = 0
        self.level = 1
        self.game_time = 0
        self.is_game_over = False
        self.score_for_next_level = 100
        self.play_start_time = time.time()
        
        # 设置蛇的初始速度
        speed = self.config.get_speed()
        self.snake.set_speed(speed)
        
        logger.info(f"新游戏开始，难度: {difficulty}, 速度: {speed}")
    
    def _cleanup(self) -> None:
        """清理游戏资源"""
        logger.info("游戏退出，清理资源")
        close_database()
        pygame.quit()
        sys.exit(0)


def main():
    """游戏入口函数"""
    try:
        game = Game()
        game.run()
    except Exception as e:
        logger.error(f"游戏发生严重错误: {e}")
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
