"""
数据库模块 (Database)
负责: 刘恒毅
功能: 实现SQLite数据库操作，管理最高分记录、玩家数据持久化
"""

import sqlite3
import os
import datetime
from typing import List, Dict, Optional, Tuple
from config import GameConfig


class DatabaseError(Exception):
    """数据库操作异常基类"""
    pass


class DatabaseManager:
    """
    数据库管理类，负责所有数据持久化操作
    
    Attributes:
        db_path: 数据库文件路径
        conn: 数据库连接对象
        
    Methods:
        init_database(): 初始化数据库表结构
        save_score(player_name, score, level, difficulty): 保存游戏分数
        get_high_scores(limit): 获取最高分列表
        get_personal_best(player_name): 获取个人最佳成绩
        clear_scores(): 清空所有分数记录
        close(): 关闭数据库连接
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        初始化数据库管理器
        
        Args:
            db_path: 数据库文件路径，默认使用配置中的路径
        """
        self.db_path = db_path or GameConfig.DB_NAME
        self.conn: Optional[sqlite3.Connection] = None
        self._connect()
        self._init_database()
    
    def _connect(self) -> None:
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            # 启用外键支持
            self.conn.execute("PRAGMA foreign_keys = ON")
            # 设置行工厂为字典形式
            self.conn.row_factory = sqlite3.Row
        except sqlite3.Error as e:
            raise DatabaseError(f"数据库连接失败: {e}")
    
    def _init_database(self) -> None:
        """初始化数据库表结构"""
        if self.conn is None:
            raise DatabaseError("数据库未连接")
        
        try:
            cursor = self.conn.cursor()
            
            # 创建分数记录表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT NOT NULL DEFAULT 'Player',
                    score INTEGER NOT NULL,
                    level INTEGER NOT NULL DEFAULT 1,
                    difficulty TEXT NOT NULL DEFAULT 'normal',
                    snake_length INTEGER NOT NULL DEFAULT 3,
                    play_time INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建玩家统计表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS player_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT UNIQUE NOT NULL,
                    total_games INTEGER NOT NULL DEFAULT 0,
                    total_score INTEGER NOT NULL DEFAULT 0,
                    highest_score INTEGER NOT NULL DEFAULT 0,
                    total_play_time INTEGER NOT NULL DEFAULT 0,
                    last_played TIMESTAMP,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 创建索引优化查询
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_scores_score 
                ON scores(score DESC)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_scores_player 
                ON scores(player_name)
            """)
            
            self.conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"初始化数据库失败: {e}")
    
    def save_score(self, player_name: str, score: int, level: int = 1,
                   difficulty: str = 'normal', snake_length: int = 3,
                   play_time: int = 0) -> bool:
        """
        保存游戏分数记录
        
        Args:
            player_name: 玩家名称
            score: 得分
            level: 达到的等级
            difficulty: 游戏难度
            snake_length: 蛇身长度
            play_time: 游戏时长（秒）
            
        Returns:
            bool: 是否保存成功
        """
        if self.conn is None:
            return False
        
        try:
            cursor = self.conn.cursor()
            
            # 插入分数记录
            cursor.execute("""
                INSERT INTO scores (player_name, score, level, difficulty, 
                                   snake_length, play_time)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (player_name, score, level, difficulty, snake_length, play_time))
            
            # 更新玩家统计
            cursor.execute("""
                INSERT INTO player_stats (player_name, total_games, total_score, 
                                         highest_score, total_play_time, last_played)
                VALUES (?, 1, ?, ?, ?, ?)
                ON CONFLICT(player_name) DO UPDATE SET
                    total_games = total_games + 1,
                    total_score = total_score + excluded.total_score,
                    highest_score = CASE 
                        WHEN excluded.highest_score > highest_score 
                        THEN excluded.highest_score 
                        ELSE highest_score 
                    END,
                    total_play_time = total_play_time + excluded.total_play_time,
                    last_played = excluded.last_played
            """, (player_name, score, score, play_time, 
                  datetime.datetime.now().isoformat()))
            
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[数据库错误] 保存分数失败: {e}")
            return False
    
    def get_high_scores(self, limit: int = 10,
                        difficulty: Optional[str] = None) -> List[Dict]:
        """
        获取最高分列表
        
        Args:
            limit: 返回记录数量限制
            difficulty: 筛选特定难度，None表示全部
            
        Returns:
            List[Dict]: 分数记录列表
        """
        if self.conn is None:
            return []
        
        try:
            cursor = self.conn.cursor()
            
            if difficulty:
                cursor.execute("""
                    SELECT player_name, score, level, difficulty, 
                           snake_length, play_time, created_at
                    FROM scores
                    WHERE difficulty = ?
                    ORDER BY score DESC
                    LIMIT ?
                """, (difficulty, limit))
            else:
                cursor.execute("""
                    SELECT player_name, score, level, difficulty,
                           snake_length, play_time, created_at
                    FROM scores
                    ORDER BY score DESC
                    LIMIT ?
                """, (limit,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"[数据库错误] 查询最高分失败: {e}")
            return []
    
    def get_personal_best(self, player_name: str) -> Optional[Dict]:
        """
        获取个人最佳成绩
        
        Args:
            player_name: 玩家名称
            
        Returns:
            Optional[Dict]: 最佳成绩记录，无记录返回None
        """
        if self.conn is None:
            return None
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT player_name, score, level, difficulty,
                       snake_length, play_time, created_at
                FROM scores
                WHERE player_name = ?
                ORDER BY score DESC
                LIMIT 1
            """, (player_name,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"[数据库错误] 查询个人最佳失败: {e}")
            return None
    
    def get_player_stats(self, player_name: str) -> Optional[Dict]:
        """
        获取玩家统计数据
        
        Args:
            player_name: 玩家名称
            
        Returns:
            Optional[Dict]: 玩家统计信息
        """
        if self.conn is None:
            return None
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT * FROM player_stats WHERE player_name = ?
            """, (player_name,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"[数据库错误] 查询玩家统计失败: {e}")
            return None
    
    def get_rank(self, player_name: str, score: int) -> int:
        """
        获取玩家分数排名
        
        Args:
            player_name: 玩家名称
            score: 分数
            
        Returns:
            int: 排名（1开始）
        """
        if self.conn is None:
            return 0
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT COUNT(*) + 1 as rank
                FROM scores
                WHERE score > ?
            """, (score,))
            
            row = cursor.fetchone()
            return row['rank'] if row else 0
        except sqlite3.Error as e:
            print(f"[数据库错误] 查询排名失败: {e}")
            return 0
    
    def clear_scores(self) -> bool:
        """
        清空所有分数记录（谨慎使用）
        
        Returns:
            bool: 是否清空成功
        """
        if self.conn is None:
            return False
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM scores")
            cursor.execute("DELETE FROM player_stats")
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"[数据库错误] 清空记录失败: {e}")
            return False
    
    def get_recent_scores(self, player_name: str,
                          limit: int = 5) -> List[Dict]:
        """
        获取玩家最近的游戏记录
        
        Args:
            player_name: 玩家名称
            limit: 返回记录数量
            
        Returns:
            List[Dict]: 最近记录列表
        """
        if self.conn is None:
            return []
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT score, level, difficulty, snake_length, 
                       play_time, created_at
                FROM scores
                WHERE player_name = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (player_name, limit))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"[数据库错误] 查询最近记录失败: {e}")
            return []
    
    def close(self) -> None:
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()
        return False


# 全局数据库实例（单例模式）
_db_instance: Optional[DatabaseManager] = None


def get_database() -> DatabaseManager:
    """
    获取数据库管理器单例实例
    
    Returns:
        DatabaseManager: 数据库管理器实例
    """
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseManager()
    return _db_instance


def close_database() -> None:
    """关闭全局数据库实例"""
    global _db_instance
    if _db_instance:
        _db_instance.close()
        _db_instance = None
