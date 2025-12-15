import os
from datetime import datetime
from .config import LOG_FILE

class Logger:
    _callbacks = []
    
    @classmethod
    def add_callback(cls, callback):
        cls._callbacks.append(callback)
    
    @classmethod
    def remove_callback(cls, callback):
        if callback in cls._callbacks:
            cls._callbacks.remove(callback)
    
    @classmethod
    def log(cls, message, level="INFO"):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}"
        
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry + "\n")
        
        for callback in cls._callbacks:
            try:
                callback(log_entry, level)
            except:
                pass
    
    @classmethod
    def info(cls, message):
        cls.log(message, "INFO")
    
    @classmethod
    def success(cls, message):
        cls.log(message, "SUCCESS")
    
    @classmethod
    def warning(cls, message):
        cls.log(message, "WARNING")
    
    @classmethod
    def error(cls, message):
        cls.log(message, "ERROR")
    
    @classmethod
    def get_history(cls, limit=100):
        if not os.path.exists(LOG_FILE):
            return []
        
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        return lines[-limit:][::-1]
    
    @classmethod
    def clear_history(cls):
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
