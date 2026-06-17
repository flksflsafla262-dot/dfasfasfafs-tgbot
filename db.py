# utils/db.py – работа с JSON
import json
import os
import time
from typing import Optional, List, Dict

class DB:
    def __init__(self, data_dir="db"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.premium_file = os.path.join(data_dir, "premium-users.json")
        self.banned_file = os.path.join(data_dir, "banned-users.json")
        self.search_dir = os.path.join(data_dir, "search_data")
        os.makedirs(self.search_dir, exist_ok=True)
        self._init_files()

    def _init_files(self):
        for f in [self.premium_file, self.banned_file]:
            if not os.path.exists(f):
                with open(f, 'w', encoding='utf-8') as fp:
                    json.dump([], fp)

    def load_json(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # Premium users
    def get_premium_users(self) -> Dict[int, Dict]:
        data = self.load_json(self.premium_file)
        # Преобразуем ключи в int
        return {int(k): v for k, v in data.items()}

    def set_premium_user(self, user_id: int, days: int):
        data = self.get_premium_users()
        expires = int(time.time()) + days * 86400
        data[user_id] = {"expires": expires, "days": days}
        # Преобразуем ключи в строки для JSON
        self.save_json(self.premium_file, {str(k): v for k, v in data.items()})

    def remove_premium_user(self, user_id: int):
        data = self.get_premium_users()
        if user_id in data:
            del data[user_id]
            self.save_json(self.premium_file, {str(k): v for k, v in data.items()})

    def is_premium(self, user_id: int) -> bool:
        data = self.get_premium_users()
        if user_id not in data:
            return False
        if data[user_id]["expires"] < int(time.time()):
            # Истекло – удаляем
            self.remove_premium_user(user_id)
            return False
        return True

    def get_premium_expiry(self, user_id: int) -> Optional[int]:
        data = self.get_premium_users()
        if user_id in data:
            return data[user_id]["expires"]
        return None

    # Banned users
    def get_banned_users(self) -> List[int]:
        return self.load_json(self.banned_file)

    def ban_user(self, user_id: int):
        banned = self.get_banned_users()
        if user_id not in banned:
            banned.append(user_id)
            self.save_json(self.banned_file, banned)

    def unban_user(self, user_id: int):
        banned = self.get_banned_users()
        if user_id in banned:
            banned.remove(user_id)
            self.save_json(self.banned_file, banned)

    def is_banned(self, user_id: int) -> bool:
        return user_id in self.get_banned_users()

    # Search data – пример поиска по телефону
    def search_by_phone(self, phone: str) -> Optional[Dict]:
        # Ищем в файлах в search_dir
        for filename in os.listdir(self.search_dir):
            if filename.endswith('.json'):
                with open(os.path.join(self.search_dir, filename), 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if phone in data:
                        return data[phone]
        return None

    def search_by_username(self, username: str) -> Optional[Dict]:
        # аналогично
        pass

    def search_by_name(self, name: str) -> Optional[Dict]:
        # аналогично
        pass