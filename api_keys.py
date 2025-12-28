import hashlib
import hmac
from datetime import datetime
from typing import Dict, Optional, Tuple
import sqlite3
import json

class APIKeyManager:
    """Manages API key generation, validation, and storage"""
    
    def __init__(self, secret_key: str, db_path: str = "bizinsights.db"):
        self.secret_key = secret_key
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database for API keys"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                api_key TEXT PRIMARY KEY,
                client_id TEXT NOT NULL,
                tier TEXT NOT NULL,
                created_at TEXT NOT NULL,
                active INTEGER DEFAULT 1,
                requests_made INTEGER DEFAULT 0,
                request_limit INTEGER DEFAULT 1000
            )
        """)
        conn.commit()
        conn.close()
    
    def generate_key(self, client_id: str, tier: str = "free") -> str:
        """Generate a new API key for a client"""
        timestamp = datetime.now().isoformat()
        raw_key = f"{client_id}:{timestamp}:{tier}"
        key_hash = hmac.new(
            self.secret_key.encode(),
            raw_key.encode(),
            hashlib.sha256
        ).hexdigest()
        
        api_key = f"sk_live_{key_hash[:32]}"
        
        # Store in database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO api_keys (api_key, client_id, tier, created_at, request_limit)
            VALUES (?, ?, ?, ?, ?)
        """, (api_key, client_id, tier, timestamp, 1000 if tier == "free" else -1))
        conn.commit()
        conn.close()
        
        return api_key
    
    def validate_key(self, api_key: str) -> Tuple[bool, Optional[Dict]]:
        """Validate an API key and return key info"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM api_keys WHERE api_key = ?", (api_key,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False, {"error": "Invalid API key"}
        
        columns = [desc[0] for desc in cursor.description]
        key_info = dict(zip(columns, row))
        
        if not key_info["active"]:
            conn.close()
            return False, {"error": "API key is inactive"}
        
        if key_info["request_limit"] != -1:
            if key_info["requests_made"] >= key_info["request_limit"]:
                conn.close()
                return False, {"error": "Rate limit exceeded"}
        
        # Increment request counter
        cursor.execute(
            "UPDATE api_keys SET requests_made = requests_made + 1 WHERE api_key = ?",
            (api_key,)
        )
        conn.commit()
        key_info["requests_made"] += 1
        conn.close()
        
        return True, key_info

