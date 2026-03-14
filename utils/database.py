from dotenv import load_dotenv
import sqlite3
import os
import logging
import time
import random


log = logging.getLogger(__name__)
load_dotenv()

class Database:
    def __init__(self):
        db_name=os.getenv("DB_NAME")
        db_path = os.path.join(os.path.dirname(__file__), '../data', db_name)
        if not os.path.exists(os.path.dirname(db_path)):
            os.makedirs(os.path.dirname(db_path))
        self.conn = sqlite3.connect(db_path, timeout=15)
        self.cursor = self.conn.cursor()
        self.last_time=0
        self.sequence = 0
        try:
            # 创建热搜原始数据表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS hot_search (
                    id TEXT PRIMARY KEY,
                    location TEXT,           -- 地区（如：北京、日本、全球）
                    platform TEXT,           -- 平台（如：微博、X、知乎）
                    title TEXT,              -- 热搜标题
                    tavily TEXT,             -- AI 处理后的文本
                    created_at DATETIME DEFAULT (datetime('now', '+8 hours')) -- 抓取时间
                )
            ''')

            # 创建 AI 总结结果表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS ai_reports (
                    id TEXT PRIMARY KEY,
                    location TEXT,           -- 地区
                    platform TEXT,           -- 平台（如：微博、X、知乎）
                    summary TEXT,            -- AI 生成的总结内容
                    report_type DATETIME,        -- 时间
                    created_at DATETIME DEFAULT (datetime('now', '+8 hours'))
                )
            ''')
            # 删除昨天的数据
            self.cursor.execute('''
                DELETE FROM ai_reports WHERE report_type < DATE('now', '-1 day')
            ''')
            self.cursor.execute('''
                DELETE FROM hot_search WHERE created_at < DATE('now', '-1 day')
            ''')
            self.conn.commit() # 提交
            log.info(f"数据库 {db_name} 初始化成功")
        except Exception as e:
            log.error(f"数据库 {db_name} 初始化失败: {e}")
    
    def __del__(self):
        self.conn.close() 
    
    def __create_news_id(self):
        timestamp_13 = int(round(time.time() * 1000))
        random_num=random.randint(100, 999)
        if timestamp_13<=self.last_time:
            self.sequence += 1
        else:
            self.sequence = 0
        self.last_time=timestamp_13
        num=f"{timestamp_13}{self.sequence:04d}{random_num}"
        return num

    def save_hot_search(self, location, platform, title, tavily):
        try:
            # 检查是否已存在相同的记录
            self.cursor.execute('''
                SELECT id FROM hot_search
                WHERE location = ? AND platform = ? AND title = ?
            ''', (location, platform, title))
            existing_record = self.cursor.fetchone()
            if existing_record:
                # log.info(f"热搜数据已存在，跳过")
                return

            self.cursor.execute('''
                INSERT INTO hot_search (id, location, platform, title, tavily)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.__create_news_id(), location, platform, title, tavily))
            self.conn.commit()
            return True
        except Exception as e:
            log.error(f"保存热搜数据失败: {e}")
            return False

    def save_ai_report(self, location, platform, summary):
        try:
            now_time_id=time.strftime("%Y-%m-%d %H", time.localtime())
            # 检查是否已存在相同的记录
            self.cursor.execute('''
                SELECT id FROM ai_reports
                WHERE location = ? AND platform = ? AND report_type = ?
            ''', (location, platform, now_time_id))
            existing_record = self.cursor.fetchone()
            if existing_record:
                # log.info(f"AI 总结数据已存在，跳过")
                return
            
            self.cursor.execute('''
                INSERT INTO ai_reports (id, location, platform, summary, report_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (self.__create_news_id(), location, platform, summary, now_time_id))
            self.conn.commit()
            return True
        except Exception as e:
            log.error(f"保存 AI 总结数据失败: {e}")
            return False