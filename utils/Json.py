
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
            return {"hot_search": [], "ai_reports": []}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            log.error(f"加载 JSON 文件失败: {e}")
            return {"hot_search": [], "ai_reports": []}
    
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
            yesterday = now - timedelta(days=1)
            yesterday_str = yesterday.strftime("%Y-%m-%d")
            
            cleaned_hot_search = []
            cleaned_ai_reports = []
            
            for item in data.get("hot_search", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str.startswith(yesterday_str):
                    continue
                cleaned_hot_search.append(item)
            
            for item in data.get("ai_reports", []):
                created_at_str = item.get("created_at", "")
                if created_at_str and created_at_str.startswith(yesterday_str):
                    continue
                cleaned_ai_reports.append(item)
            
            data["hot_search"] = cleaned_hot_search
            data["ai_reports"] = cleaned_ai_reports
            
            self._save_json_data(file_path, data)
            log.info(f"已清理昨天的Json数据 ({yesterday_str})")
        except Exception as e:
            log.error(f"清理昨天数据失败: {e}")
    
    def save_hot_search(self, location, platform, title, tavily):
        try:
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            for item in data["hot_search"]:
                if item["location"] == location and item["platform"] == platform and item["title"] == title:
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
            return True
        except Exception as e:
            log.error(f"保存热搜数据到 JSON 失败: {e}")
            return False
    
    def save_ai_report(self, location, platform, summary):
        try:
            file_path = self._get_json_file_path()
            data = self._load_json_data(file_path)
            
            now_time_id = time.strftime("%Y-%m-%d %H", time.localtime())
            
            for item in data["ai_reports"]:
                if item["location"] == location and item["platform"] == platform and item["report_type"] == now_time_id:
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
            return True
        except Exception as e:
            log.error(f"保存 AI 总结到 JSON 失败: {e}")
            return False