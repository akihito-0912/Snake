"""
用户界面模块 (UI)
负责: 王裕
功能: 实现游戏菜单、暂停界面、游戏结束界面、分数显示等UI组件
"""

import pygame
import os
from typing import List, Tuple, Optional, Callable
from enum import Enum, auto
from config import GameConfig
from utils import format_score, format_time, lerp_color

# 中文字体路径（Windows系统）
CHINESE_FONT_PATH = r'C:\Windows\Fonts\simhei.ttf'


def get_chinese_font(size: int) -> pygame.font.Font:
    """获取支持中文的字体"""
    if os.path.exists(CHINESE_FONT_PATH):
        return pygame.font.Font(CHINESE_FONT_PATH, size)
    # 备用：使用系统默认字体
    return pygame.font.Font(None, size)


class GameState(Enum):
    """游戏状态枚举"""
    MENU = auto()       # 主菜单
    PLAYING = auto()    # 游戏进行中
    PAUSED = auto()     # 暂停
    GAME_OVER = auto()  # 游戏结束
    SETTINGS = auto()   # 设置界面
    HIGH_SCORES = auto() # 排行榜


class Button:
    """
    按钮组件类
    
    Attributes:
        rect: 按钮矩形区域
        text: 按钮文本
        callback: 点击回调函数
        enabled: 是否可用
    """
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 text: str, callback: Optional[Callable] = None,
                 font_size: int = 28):
        """
        初始化按钮
        
        Args:
            x, y: 左上角坐标
            width, height: 宽高
            text: 按钮文本
            callback: 点击回调函数
            font_size: 字体大小
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.enabled = True
        self.hovered = False
        self.font_size = font_size
        
        # 颜色配置
        self.color_normal = (59, 130, 246)
        self.color_hover = (37, 99, 235)
        self.color_disabled = (100, 116, 139)
        self.color_text = (255, 255, 255)
        
        # 动画
        self.hover_scale = 1.0
        self.target_scale = 1.0
    
    def update(self, delta_time: float) -> None:
        """更新按钮动画状态"""
        # 平滑缩放动画
        if self.hovered and self.enabled:
            self.target_scale = 1.05
        else:
            self.target_scale = 1.0
        
        self.hover_scale += (self.target_scale - self.hover_scale) * delta_time * 10
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        绘制按钮
        
        Args:
            screen: Pygame屏幕对象
        """
        if not self.enabled:
            color = self.color_disabled
        elif self.hovered:
            color = self.color_hover
        else:
            color = self.color_normal
        
        # 计算缩放后的矩形
        scaled_width = int(self.rect.width * self.hover_scale)
        scaled_height = int(self.rect.height * self.hover_scale)
        scaled_x = self.rect.centerx - scaled_width // 2
        scaled_y = self.rect.centery - scaled_height // 2
        scaled_rect = pygame.Rect(scaled_x, scaled_y, scaled_width, scaled_height)
        
        # 绘制按钮背景
        pygame.draw.rect(screen, color, scaled_rect, border_radius=8)
        
        # 绘制边框
        border_color = (255, 255, 255) if self.hovered else (148, 163, 184)
        pygame.draw.rect(screen, border_color, scaled_rect, width=2, border_radius=8)
        
        # 绘制文本
        font = get_chinese_font(self.font_size + 4)
        text_surface = font.render(self.text, True, self.color_text)
        text_rect = text_surface.get_rect(center=scaled_rect.center)
        screen.blit(text_surface, text_rect)
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理鼠标事件
        
        Args:
            event: Pygame事件
            
        Returns:
            bool: 是否触发了点击
        """
        if not self.enabled:
            return False
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        
        return False


class UIManager:
    """
    UI管理器，管理所有游戏界面
    
    负责绘制：
    - 主菜单界面
    - 游戏HUD（分数、等级等）
    - 暂停界面
    - 游戏结束界面
    - 设置界面
    - 排行榜界面
    """
    
    def __init__(self, screen: pygame.Surface):
        """
        初始化UI管理器
        
        Args:
            screen: Pygame屏幕对象
        """
        self.screen = screen
        self.state = GameState.MENU
        self.buttons: List[Button] = []
        # 使用系统黑体字体，支持中文显示
        self.title_font = get_chinese_font(64)
        self.subtitle_font = get_chinese_font(42)
        self.normal_font = get_chinese_font(28)
        self.small_font = get_chinese_font(22)
        
        # 菜单动画
        self.menu_timer = 0.0
        
        # 排行榜数据缓存
        self.high_scores_data: List[dict] = []
        
        # 当前选中的难度
        self.selected_difficulty = 'normal'
        
        # 构建菜单按钮
        self._build_menu_buttons()
    
    def _build_menu_buttons(self) -> None:
        """构建主菜单按钮"""
        self.buttons.clear()
        
        screen_w = GameConfig.SCREEN_WIDTH
        screen_h = GameConfig.SCREEN_HEIGHT
        btn_w, btn_h = 200, 50
        start_y = screen_h // 2 - 50
        gap = 70
        
        # 开始游戏按钮
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y,
            btn_w, btn_h, "开始游戏",
            lambda: self._set_state(GameState.PLAYING)
        ))
        
        # 排行榜按钮
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y + gap,
            btn_w, btn_h, "排行榜",
            lambda: self._set_state(GameState.HIGH_SCORES)
        ))
        
        # 设置按钮
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y + gap * 2,
            btn_w, btn_h, "设置",
            lambda: self._set_state(GameState.SETTINGS)
        ))
        
        # 退出按钮
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y + gap * 3,
            btn_w, btn_h, "退出游戏",
            lambda: pygame.event.post(pygame.event.Event(pygame.QUIT))
        ))
    
    def _build_pause_buttons(self) -> None:
        """构建暂停界面按钮"""
        self.buttons.clear()
        
        screen_w = GameConfig.SCREEN_WIDTH
        screen_h = GameConfig.SCREEN_HEIGHT
        btn_w, btn_h = 200, 50
        start_y = screen_h // 2 - 80
        gap = 70
        
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y,
            btn_w, btn_h, "继续游戏",
            lambda: self._set_state(GameState.PLAYING)
        ))
        
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y + gap,
            btn_w, btn_h, "返回菜单",
            lambda: self._set_state(GameState.MENU)
        ))
    
    def _build_game_over_buttons(self) -> None:
        """构建游戏结束界面按钮"""
        self.buttons.clear()
        
        screen_w = GameConfig.SCREEN_WIDTH
        screen_h = GameConfig.SCREEN_HEIGHT
        btn_w, btn_h = 200, 50
        start_y = screen_h // 2 + 50
        gap = 70
        
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y,
            btn_w, btn_h, "再来一局",
            lambda: self._set_state(GameState.PLAYING)
        ))
        
        self.buttons.append(Button(
            screen_w // 2 - btn_w // 2, start_y + gap,
            btn_w, btn_h, "返回菜单",
            lambda: self._set_state(GameState.MENU)
        ))
    
    def _build_settings_buttons(self) -> None:
        """构建设置界面按钮"""
        self.buttons.clear()
        
        screen_w = GameConfig.SCREEN_WIDTH
        screen_h = GameConfig.SCREEN_HEIGHT
        btn_w, btn_h = 150, 45
        
        # 难度选择按钮
        difficulties = ['easy', 'normal', 'hard']
        labels = ['简单', '普通', '困难']
        start_x = screen_w // 2 - (btn_w * 3 + 40) // 2
        y = screen_h // 2 - 80
        
        for i, (diff, label) in enumerate(zip(difficulties, labels)):
            btn = Button(
                start_x + i * (btn_w + 20), y,
                btn_w, btn_h, label,
                lambda d=diff: self._set_difficulty(d)
            )
            btn.color_normal = (34, 197, 94) if diff == 'easy' else \
                              (249, 115, 22) if diff == 'normal' else \
                              (239, 68, 68)
            self.buttons.append(btn)
        
        # 返回按钮
        self.buttons.append(Button(
            screen_w // 2 - 100, screen_h // 2 + 100,
            200, 50, "返回",
            lambda: self._set_state(GameState.MENU)
        ))
    
    def _set_state(self, state: GameState) -> None:
        """设置游戏状态并重新构建对应按钮"""
        self.state = state
        
        if state == GameState.MENU:
            self._build_menu_buttons()
        elif state == GameState.PAUSED:
            self._build_pause_buttons()
        elif state == GameState.GAME_OVER:
            self._build_game_over_buttons()
        elif state == GameState.SETTINGS:
            self._build_settings_buttons()
    
    def _set_difficulty(self, difficulty: str) -> None:
        """设置游戏难度"""
        self.selected_difficulty = difficulty
        # 更新按钮视觉状态
        for btn in self.buttons:
            if btn.text in ['简单', '普通', '困难']:
                btn.enabled = True
    
    def get_selected_difficulty(self) -> str:
        """获取当前选中的难度"""
        return self.selected_difficulty
    
    def update(self, delta_time: float) -> None:
        """更新UI状态"""
        self.menu_timer += delta_time
        for button in self.buttons:
            button.update(delta_time)
    
    def draw(self, score: int = 0, level: int = 1, 
             game_time: int = 0, snake_length: int = 3) -> None:
        """
        根据当前状态绘制对应界面
        
        Args:
            score: 当前分数
            level: 当前等级
            game_time: 游戏时长（秒）
            snake_length: 蛇身长度
        """
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_hud(score, level, game_time, snake_length)
        elif self.state == GameState.PAUSED:
            self._draw_pause_overlay()
        elif self.state == GameState.GAME_OVER:
            self._draw_game_over(score, level, game_time)
        elif self.state == GameState.SETTINGS:
            self._draw_settings()
        elif self.state == GameState.HIGH_SCORES:
            self._draw_high_scores()
    
    def _draw_menu(self) -> None:
        """绘制主菜单界面"""
        # 绘制背景
        self.screen.fill(GameConfig.COLOR_BACKGROUND)
        
        # 绘制标题
        title = self.title_font.render("贪吃蛇", True, GameConfig.COLOR_TEXT)
        title_rect = title.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 120))
        
        # 标题浮动动画
        offset_y = int(5 * (self.menu_timer * 2 % 6.28).sin if hasattr((self.menu_timer * 2 % 6.28), 'sin') else 0)
        # 简化：使用正弦近似
        import math
        offset_y = int(5 * math.sin(self.menu_timer * 2))
        title_rect.y += offset_y
        
        self.screen.blit(title, title_rect)
        
        # 绘制副标题
        subtitle = self.subtitle_font.render("Snake Game", True, (148, 163, 184))
        subtitle_rect = subtitle.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 180))
        self.screen.blit(subtitle, subtitle_rect)
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)
        
        # 绘制版本信息
        version = self.small_font.render("v1.0 | 软件工程2402班", True, (100, 116, 139))
        version_rect = version.get_rect(
            bottomright=(GameConfig.SCREEN_WIDTH - 20, GameConfig.SCREEN_HEIGHT - 20)
        )
        self.screen.blit(version, version_rect)
    
    def _draw_hud(self, score: int, level: int, 
                  game_time: int, snake_length: int) -> None:
        """
        绘制游戏HUD（ heads-up display ）
        
        Args:
            score: 当前分数
            level: 当前等级
            game_time: 游戏时长
            snake_length: 蛇身长度
        """
        # 半透明背景条
        hud_height = 40
        hud_surface = pygame.Surface((GameConfig.SCREEN_WIDTH, hud_height))
        hud_surface.fill((15, 23, 42))
        hud_surface.set_alpha(200)
        self.screen.blit(hud_surface, (0, 0))
        
        # 分数
        score_text = self.normal_font.render(
            f"分数: {format_score(score)}", True, GameConfig.COLOR_SCORE
        )
        self.screen.blit(score_text, (20, 8))
        
        # 等级
        level_text = self.normal_font.render(
            f"等级: {level}", True, GameConfig.COLOR_TEXT
        )
        self.screen.blit(level_text, (200, 8))
        
        # 长度
        length_text = self.normal_font.render(
            f"长度: {snake_length}", True, GameConfig.COLOR_TEXT
        )
        self.screen.blit(length_text, (320, 8))
        
        # 时间
        time_text = self.normal_font.render(
            f"时间: {format_time(game_time)}", True, (148, 163, 184)
        )
        self.screen.blit(time_text, (460, 8))
        
        # 难度
        diff_labels = {'easy': '简单', 'normal': '普通', 'hard': '困难'}
        diff_text = self.normal_font.render(
            f"难度: {diff_labels.get(self.selected_difficulty, '普通')}", 
            True, (148, 163, 184)
        )
        self.screen.blit(diff_text, (620, 8))
    
    def _draw_pause_overlay(self) -> None:
        """绘制暂停界面覆盖层"""
        # 半透明遮罩
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        # 暂停标题
        title = self.title_font.render("游戏暂停", True, GameConfig.COLOR_TEXT)
        title_rect = title.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # 提示文字
        hint = self.normal_font.render("按 ESC 继续游戏", True, (148, 163, 184))
        hint_rect = hint.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 220))
        self.screen.blit(hint, hint_rect)
        
        # 按钮
        for button in self.buttons:
            button.draw(self.screen)
    
    def _draw_game_over(self, score: int, level: int, game_time: int) -> None:
        """绘制游戏结束界面"""
        # 半透明遮罩
        overlay = pygame.Surface((GameConfig.SCREEN_WIDTH, GameConfig.SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(200)
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束标题
        title = self.title_font.render("游戏结束", True, (239, 68, 68))
        title_rect = title.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 120))
        self.screen.blit(title, title_rect)
        
        # 统计信息
        stats_y = 200
        gap = 40
        
        stats = [
            (f"最终分数: {format_score(score)}", GameConfig.COLOR_SCORE),
            (f"达到等级: {level}", GameConfig.COLOR_TEXT),
            (f"游戏时长: {format_time(game_time)}", GameConfig.COLOR_TEXT),
        ]
        
        for i, (text, color) in enumerate(stats):
            stat_text = self.subtitle_font.render(text, True, color)
            stat_rect = stat_text.get_rect(
                center=(GameConfig.SCREEN_WIDTH // 2, stats_y + i * gap)
            )
            self.screen.blit(stat_text, stat_rect)
        
        # 按钮
        for button in self.buttons:
            button.draw(self.screen)
    
    def _draw_settings(self) -> None:
        """绘制设置界面"""
        self.screen.fill(GameConfig.COLOR_BACKGROUND)
        
        # 标题
        title = self.title_font.render("游戏设置", True, GameConfig.COLOR_TEXT)
        title_rect = title.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # 难度标签
        diff_label = self.subtitle_font.render("选择难度:", True, GameConfig.COLOR_TEXT)
        diff_rect = diff_label.get_rect(
            center=(GameConfig.SCREEN_WIDTH // 2, GameConfig.SCREEN_HEIGHT // 2 - 140)
        )
        self.screen.blit(diff_label, diff_rect)
        
        # 难度说明
        diff_info = {
            'easy': '移动速度慢，适合新手',
            'normal': '标准速度，平衡体验',
            'hard': '高速挑战，高手专属'
        }
        info_text = self.normal_font.render(
            diff_info.get(self.selected_difficulty, ''), True, (148, 163, 184)
        )
        info_rect = info_text.get_rect(
            center=(GameConfig.SCREEN_WIDTH // 2, GameConfig.SCREEN_HEIGHT // 2 - 20)
        )
        self.screen.blit(info_text, info_rect)
        
        # 按钮
        for button in self.buttons:
            button.draw(self.screen)
    
    def _draw_high_scores(self) -> None:
        """绘制排行榜界面"""
        self.screen.fill(GameConfig.COLOR_BACKGROUND)
        
        # 标题
        title = self.title_font.render("排行榜", True, GameConfig.COLOR_TEXT)
        title_rect = title.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)
        
        # 表头
        headers = ["排名", "玩家", "分数", "等级", "难度", "日期"]
        header_x = [80, 180, 320, 440, 540, 640]
        
        for x, header in zip(header_x, headers):
            text = self.normal_font.render(header, True, (148, 163, 184))
            self.screen.blit(text, (x, 140))
        
        # 分隔线
        pygame.draw.line(
            self.screen, (51, 65, 85),
            (50, 175), (GameConfig.SCREEN_WIDTH - 50, 175), 2
        )
        
        # 分数记录
        if self.high_scores_data:
            for i, record in enumerate(self.high_scores_data[:10]):
                y = 200 + i * 35
                color = GameConfig.COLOR_TEXT if i > 0 else (249, 115, 22)
                
                # 排名
                rank_text = self.normal_font.render(f"#{i + 1}", True, color)
                self.screen.blit(rank_text, (header_x[0], y))
                
                # 玩家名
                name_text = self.normal_font.render(
                    str(record.get('player_name', 'Unknown'))[:10], True, color
                )
                self.screen.blit(name_text, (header_x[1], y))
                
                # 分数
                score_text = self.normal_font.render(
                    format_score(record.get('score', 0)), True, color
                )
                self.screen.blit(score_text, (header_x[2], y))
                
                # 等级
                level_text = self.normal_font.render(
                    str(record.get('level', 1)), True, color
                )
                self.screen.blit(level_text, (header_x[3], y))
                
                # 难度
                diff_text = self.normal_font.render(
                    str(record.get('difficulty', 'normal')), True, color
                )
                self.screen.blit(diff_text, (header_x[4], y))
                
                # 日期
                date_str = str(record.get('created_at', ''))[:10]
                date_text = self.normal_font.render(date_str, True, color)
                self.screen.blit(date_text, (header_x[5], y))
        else:
            # 无记录提示
            no_data = self.subtitle_font.render("暂无记录", True, (100, 116, 139))
            no_data_rect = no_data.get_rect(center=(GameConfig.SCREEN_WIDTH // 2, 300))
            self.screen.blit(no_data, no_data_rect)
        
        # 返回按钮
        back_btn = Button(
            GameConfig.SCREEN_WIDTH // 2 - 100, GameConfig.SCREEN_HEIGHT - 80,
            200, 50, "返回菜单",
            lambda: self._set_state(GameState.MENU)
        )
        back_btn.draw(self.screen)
        self.buttons = [back_btn]
    
    def set_high_scores(self, scores: List[dict]) -> None:
        """
        设置排行榜数据
        
        Args:
            scores: 分数记录列表
        """
        self.high_scores_data = scores
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        处理UI事件
        
        Args:
            event: Pygame事件
            
        Returns:
            bool: 是否有按钮被点击
        """
        for button in self.buttons:
            if button.handle_event(event):
                return True
        return False
    
    def set_state(self, state: GameState) -> None:
        """外部设置游戏状态"""
        self._set_state(state)
    
    def get_state(self) -> GameState:
        """获取当前游戏状态"""
        return self.state
