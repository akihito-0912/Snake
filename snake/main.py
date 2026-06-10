#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
贪吃蛇游戏 - 主入口文件
======================

游戏名称: 贪吃蛇 (Snake Game)
开发团队: 软件工程2402班
团队成员: 郭智豪、吴方州、刘恒毅、王裕、肖哲轩

运行方式:
    python main.py

依赖:
    - Python 3.7+
    - pygame 2.0+

项目结构:
    snake_game/
    ├── main.py      # 主入口 (本文件)
    ├── config.py    # 游戏配置
    ├── snake.py     # 蛇类模块
    ├── food.py      # 食物模块
    ├── game.py      # 游戏主控
    ├── ui.py        # 用户界面
    ├── database.py  # 数据持久化
    └── utils.py     # 工具函数
"""

import sys
import os

# 确保当前目录在路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game import main

if __name__ == "__main__":
    main()
