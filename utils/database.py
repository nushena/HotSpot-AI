from dotenv import load_dotenv
import sqlite3
import os
import logging
import time
import random
from datetime import datetime


log = logging.getLogger(__name__)
load_dotenv()

class Database:
    def __init__(self):
        self.saveAsDB = os.getenv("saveAsDB", "True").lower() == "true"
        if not self.saveAsDB:
            return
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
            
            # 创建今日总结表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS today_reports (
                    id TEXT PRIMARY KEY,
                    location TEXT,           -- 地区
                    platform TEXT,           -- 平台（如：微博、X、知乎）
                    summary TEXT,            -- AI 生成的总结内容
                    report_type DATETIME,        -- 时间（日期）
                    created_at DATETIME DEFAULT (datetime('now', '+8 hours'))
                )
            ''')
            # 创建系统日志表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id TEXT PRIMARY KEY,
                    message TEXT,
                    created_at DATETIME DEFAULT (datetime('now', '+8 hours'))
                )
            ''')
            # 删除旧数据（保留最近4天）
            self.cursor.execute('''
                DELETE FROM ai_reports WHERE report_type < DATE('now', '-4 day')
            ''')
            self.cursor.execute('''
                DELETE FROM hot_search WHERE created_at < DATE('now', '-4 day')
            ''')
            self.cursor.execute('''
                DELETE FROM today_reports WHERE report_type < DATE('now', '-4 day')
            ''')
            self.cursor.execute('''
                DELETE FROM system_logs WHERE created_at < DATE('now', '-4 day')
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
            if not self.saveAsDB:
                return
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
            if not self.saveAsDB:
                return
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

    def save_today_report(self, location, platform, summary):
        try:
            if not self.saveAsDB:
                return
            now_time_id = time.strftime("%Y-%m-%d", time.localtime())
            # 检查是否已存在相同的记录
            self.cursor.execute('''
                SELECT id FROM today_reports
                WHERE location = ? AND platform = ? AND report_type = ?
            ''', (location, platform, now_time_id))
            existing_record = self.cursor.fetchone()
            
            if existing_record:
                # 更新现有记录
                self.cursor.execute('''
                    UPDATE today_reports 
                    SET summary = ?, created_at = datetime('now', '+8 hours')
                    WHERE location = ? AND platform = ? AND report_type = ?
                ''', (summary, location, platform, now_time_id))
                self.conn.commit()
                log.debug(f"更新今日总结数据成功: {location}-{platform}-{now_time_id}")
            else:
                # 插入新记录
                self.cursor.execute('''
                    INSERT INTO today_reports (id, location, platform, summary, report_type)
                    VALUES (?, ?, ?, ?, ?)
                ''', (self.__create_news_id(), location, platform, summary, now_time_id))
                self.conn.commit()
                log.debug(f"保存今日总结数据成功: {location}-{platform}-{now_time_id}")
            return True
        except Exception as e:
            log.error(f"保存今日总结数据失败: {e}")
            return False

    def save_system_log(self, message):
        try:
            if not self.saveAsDB:
                return
            self.cursor.execute(
                'INSERT INTO system_logs (id, message) VALUES (?, ?)',
                (self.__create_news_id(), message)
            )
            self.conn.commit()
            return True
        except Exception as e:
            log.error(f"保存系统日志失败: {e}")
            return False

    def get_day_reports(self, location, platform):
        try:
            if not self.saveAsDB:
                return
            now = datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            
            query = "SELECT location, platform, title, tavily, created_at FROM hot_search WHERE created_at >= ?"
            params = [f"{today_str} 00:00:00"]
            
            if location:
                query += " AND location = ?"
                params.append(location)
            
            if platform:
                query += " AND platform = ?"
                params.append(platform)
            
            self.cursor.execute(query, params)
            rows = self.cursor.fetchall()
            
            filtered_items = []
            for row in rows:
                item = f"地址：{row[0]}，平台：{row[1]}，标题：{row[2]}，Tavily总结：{row[3]}，收录时间：{row[4]}"
                filtered_items.append(item)
            
            return filtered_items
        except Exception as e:
            log.error(f"获取今日热搜数据失败: {e}")
            return []
