
import os
import json
import time
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
import logging

log = logging.getLogger(__name__)
load_dotenv()

class SaveJson:
    def __init__(self):
        self.saveAsJson = os.getenv("saveAsJson", "True").lower() == "true"
        if not self.saveAsJson:
            return
        self.Json_NAME = os.getenv("Json_NAME", "news.json")
        self.data_dir = os.path.join(os.path.dirname(__file__), '../data')
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        self.last_time = 0
        self.sequence = 0
        self._clean_old_data()
    
    def _get_json_file_path(self):
        return os.path.join(self.data_dir, "news.json")
    
    def _load_json_data(self, file_path):
        if not os.path.exists(file_path):
            return {"hot_search": [], "ai_reports": [], "system_logs": []}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log.error(f"加载 JSON 文件失败: {e}")
            return {"hot_search": [], "ai_reports": [], "system_logs": []}
    
    def _save_json_data(self, file_path, data):
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            log.error(f"保存 JSON 文件失败: {e}")
            return False
    
    def _create_news_id(self):
        timestamp_13 = int(round(time.time() * 1000))
        random_num = random.randint(100, 999)
        if timestamp_13 <= self.last_time:
            self.sequence += 1
        else:
            self.sequence = 0
        self.last_time = timestamp_13
        num = f"{timestamp_13}{self.sequence:04d}{random_num}"
        return num
    
    def _clean_old_data(self):
        try:
            file_path = self._get_json_file_path()
            
            if not os.path.exists(file_path):
                return
            
            data = self._load_json_data(file_path)
            
            now = datetime.now()
            four_days_ago = now - timedelta(days=4)
            four_days_ago_str = four_days_ago.strftime("%Y-%m-%d")
            
            cleaned_hot_search = []
            cleaned_ai_reports = []
            cleaned_today_reports = []
            
            for item in data.get("hot_search", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str[:10] < four_days_ago_str:
                    continue
                cleaned_hot_search.append(item)
            
            for item in data.get("ai_reports", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str[:10] < four_days_ago_str:
                    continue
                cleaned_ai_reports.append(item)
            
            for item in data.get("today_reports", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str[:10] < four_days_ago_str:
                    continue
                cleaned_today_reports.append(item)
            
            data["hot_search"] = cleaned_hot_search
            data["ai_reports"] = cleaned_ai_reports
            data["today_reports"] = cleaned_today_reports

            cleaned_system_logs = []
            for item in data.get("system_logs", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str[:10] < four_days_ago_str:
                    continue
                cleaned_system_logs.append(item)
            data["system_logs"] = cleaned_system_logs
            
            self._save_json_data(file_path, data)
            log.info(f"已清理4天前的Json数据 (保留{four_days_ago_str}之后的数据)")
        except Exception as e:
            log.error(f"清理旧数据失败: {e}")
    
    def save_hot_search(self, location, platform, title, tavily):
        try:
            if not self.saveAsJson:
                return
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            for item in data["hot_search"]:
                if item["location"] == location and item["platform"] == platform and item["title"] == title:
                    # log.info(f"热搜数据已存在，跳过: {location}-{platform}-{title}")
                    return
            
            new_record = {
                "id": self._create_news_id(),
                "location": location,
                "platform": platform,
                "title": title,
                "tavily": tavily,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            data["hot_search"].append(new_record)
            self._save_json_data(file_path, data)
            # log.info(f"保存热搜数据成功: {location}-{platform}-{title}")
            return True
        except Exception as e:
            log.error(f"保存热搜数据到 JSON 失败: {e}")
            return False
    
    def save_today_ai_report(self, location, platform, summary):
        try:
            if not self.saveAsJson:
                return
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            now_time_id = time.strftime("%Y-%m-%d", time.localtime())
            
            if "today_reports" not in data:
                data["today_reports"] = []
            
            # 查找并更新或插入记录
            found = False
            for item in data["today_reports"]:
                if item["location"] == location and item["platform"] == platform and item["report_type"] == now_time_id:
                    # 更新现有记录
                    item["summary"] = summary
                    item["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    found = True
                    log.info(f"更新今日总结数据成功: {location}-{platform}-{now_time_id}")
                    break
            
            if not found:
                # 插入新记录
                new_record = {
                    "id": self._create_news_id(),
                    "location": location,
                    "platform": platform,
                    "summary": summary,
                    "report_type": now_time_id,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                data["today_reports"].append(new_record)
                log.info(f"保存今日总结数据成功: {location}-{platform}-{now_time_id}")
            
            self._save_json_data(file_path, data)
            return True
        except Exception as e:
            log.error(f"保存今日总结到 JSON 失败: {e}")
            return False

    def save_ai_report(self, location, platform, summary):
        try:
            if not self.saveAsJson:
                return
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            now_time_id = time.strftime("%Y-%m-%d %H", time.localtime())
            
            for item in data["ai_reports"]:
                if item["location"] == location and item["platform"] == platform and item["report_type"] == now_time_id:
                    log.info(f"AI 总结数据已存在，跳过: {location}-{platform}-{now_time_id}")
                    return
            
            new_record = {
                "id": self._create_news_id(),
                "location": location,
                "platform": platform,
                "summary": summary,
                "report_type": now_time_id,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            data["ai_reports"].append(new_record)
            self._save_json_data(file_path, data)
            log.info(f"保存 AI 总结数据成功: {location}-{platform}-{now_time_id}")
            return True
        except Exception as e:
            log.error(f"保存 AI 总结到 JSON 失败: {e}")
            return False

    def save_system_log(self, message):
        try:
            if not self.saveAsJson:
                return
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            if "system_logs" not in data:
                data["system_logs"] = []
            new_record = {
                "id": self._create_news_id(),
                "message": message,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            data["system_logs"].append(new_record)
            self._save_json_data(file_path, data)
            return True
        except Exception as e:
            log.error(f"保存系统日志到 JSON 失败: {e}")
            return False

    def get_day_report(self, location, platform):
        try:
            if not self.saveAsJson:
                return
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            now = datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            
            filtered_items = []
            
            for item in data.get("hot_search", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str.startswith(today_str):
                    if location and item.get("location") != location:
                        continue
                    if platform and item.get("platform") != platform:
                        continue
                    item=f"地址：{item['location']}，平台：{item['platform']}，标题：{item['title']}，Tavily总结：{item['tavily']}，收录时间：{item['created_at']}"
                    filtered_items.append(item)
            
            return filtered_items
        except Exception as e:
            log.error(f"获取今日热搜数据失败: {e}")
            return []
