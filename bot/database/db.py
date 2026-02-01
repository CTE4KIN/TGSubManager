# База данных

# bot/database/db.py
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Any
from .. import config

conn = sqlite3.connect(config.DB_FILE, check_same_thread=False)
cursor = conn.cursor()

# Инициализация таблиц
def init_db():
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS usdt_rate (
        rate REAL NOT NULL,
        last_updated TEXT NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS blacklist (
        user_id INTEGER PRIMARY KEY,
        block_until TEXT NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS subscriptions (
        user_id INTEGER PRIMARY KEY,
        end_time TEXT NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stats (
        type TEXT PRIMARY KEY,
        count INTEGER NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nomoney_stats (
        type TEXT PRIMARY KEY,
        count INTEGER NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS napomni (
        user_id INTEGER PRIMARY KEY,
        start_time TEXT NOT NULL,
        reminder_sent BOOLEAN NOT NULL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS stars_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        stars_amount INTEGER NOT NULL,
        duration INTEGER NOT NULL,
        amount_rub INTEGER NOT NULL,
        timestamp TEXT NOT NULL
    )
    ''')
    conn.commit()

    # Инициализация дефолтных значений
    if not cursor.execute("SELECT * FROM usdt_rate").fetchone():
        cursor.execute("INSERT INTO usdt_rate (rate, last_updated) VALUES (?, ?)", (82.28, datetime.now().isoformat()))
    for stat_type in ['3_days', '1_month', '3_months']:
        if not cursor.execute("SELECT * FROM stats WHERE type = ?", (stat_type,)).fetchone():
            cursor.execute("INSERT INTO stats (type, count) VALUES (?, ?)", (stat_type, 0))
        if not cursor.execute("SELECT * FROM nomoney_stats WHERE type = ?", (stat_type,)).fetchone():
            cursor.execute("INSERT INTO nomoney_stats (type, count) VALUES (?, ?)", (stat_type, 0))
    conn.commit()

init_db()

# Функции для usdt_rate
def load_usdt_rate() -> Dict[str, Any]:
    row = cursor.execute("SELECT rate, last_updated FROM usdt_rate").fetchone()
    return {"rate": row[0], "last_updated": row[1]}

def save_usdt_rate(rate: float):
    last_updated = datetime.now().isoformat()
    cursor.execute("UPDATE usdt_rate SET rate = ?, last_updated = ?", (rate, last_updated))
    conn.commit()

# Функции для blacklist
def load_blacklist() -> Dict[str, str]:
    rows = cursor.execute("SELECT user_id, block_until FROM blacklist").fetchall()
    return {str(row[0]): row[1] for row in rows}

def save_blacklist(blacklist: Dict[str, str]):
    cursor.execute("DELETE FROM blacklist")
    for user_id, block_until in blacklist.items():
        cursor.execute("INSERT INTO blacklist (user_id, block_until) VALUES (?, ?)", (int(user_id), block_until))
    conn.commit()

def is_user_blocked(user_id: int) -> bool:
    block_until = cursor.execute("SELECT block_until FROM blacklist WHERE user_id = ?", (user_id,)).fetchone()
    if block_until:
        block_until = datetime.fromisoformat(block_until[0])
        if datetime.now() < block_until:
            return True
        else:
            cursor.execute("DELETE FROM blacklist WHERE user_id = ?", (user_id,))
            conn.commit()
    return False

# Функции для subscriptions
def load_subscriptions() -> Dict[str, str]:
    rows = cursor.execute("SELECT user_id, end_time FROM subscriptions").fetchall()
    return {str(row[0]): row[1] for row in rows}

def save_subscriptions(subscriptions: Dict[str, str]):
    cursor.execute("DELETE FROM subscriptions")
    for user_id, end_time in subscriptions.items():
        cursor.execute("INSERT INTO subscriptions (user_id, end_time) VALUES (?, ?)", (int(user_id), end_time))
    conn.commit()

# Функции для users
def load_users() -> List[str]:
    rows = cursor.execute("SELECT user_id FROM users").fetchall()
    return [str(row[0]) for row in rows]

def save_users(users: List[str]):
    cursor.execute("DELETE FROM users")
    for user_id in users:
        cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (int(user_id),))
    conn.commit()

def add_user(user_id: int):
    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
    conn.commit()

# Функции для napomni
def load_napomni() -> Dict[str, Dict[str, Any]]:
    rows = cursor.execute("SELECT user_id, start_time, reminder_sent FROM napomni").fetchall()
    return {str(row[0]): {"start_time": row[1], "reminder_sent": bool(row[2])} for row in rows}

def save_napomni(napomni: Dict[str, Dict[str, Any]]):
    cursor.execute("DELETE FROM napomni")
    for user_id, data in napomni.items():
        cursor.execute("INSERT INTO napomni (user_id, start_time, reminder_sent) VALUES (?, ?, ?)",
                       (int(user_id), data["start_time"], data["reminder_sent"]))
    conn.commit()

def record_start_time(user_id: int):
    start_time = datetime.now().isoformat()
    cursor.execute("INSERT OR REPLACE INTO napomni (user_id, start_time, reminder_sent) VALUES (?, ?, ?)",
                   (user_id, start_time, False))
    conn.commit()

# Функции для stats
def load_stats() -> Dict[str, int]:
    rows = cursor.execute("SELECT type, count FROM stats").fetchall()
    return {row[0]: row[1] for row in rows}

def save_stats(stats: Dict[str, int]):
    for stat_type, count in stats.items():
        cursor.execute("UPDATE stats SET count = ? WHERE type = ?", (count, stat_type))
    conn.commit()

def update_stats(duration: int):
    stat_type = {3: '3_days', 30: '1_month', 90: '3_months'}.get(duration)
    if stat_type:
        cursor.execute("UPDATE stats SET count = count + 1 WHERE type = ?", (stat_type,))
        conn.commit()

# Функции для nomoney_stats
def load_nomoney_stats() -> Dict[str, int]:
    rows = cursor.execute("SELECT type, count FROM nomoney_stats").fetchall()
    return {row[0]: row[1] for row in rows}

def save_nomoney_stats(stats: Dict[str, int]):
    for stat_type, count in stats.items():
        cursor.execute("UPDATE nomoney_stats SET count = ? WHERE type = ?", (count, stat_type))
    conn.commit()

def update_nomoney_stats(duration: int):
    stat_type = {3: '3_days', 30: '1_month', 90: '3_months'}.get(duration)
    if stat_type:
        cursor.execute("UPDATE nomoney_stats SET count = count + 1 WHERE type = ?", (stat_type,))
        conn.commit()

# Функции для stars_logs
def load_stars_logs() -> List[Dict[str, Any]]:
    rows = cursor.execute("SELECT user_id, stars_amount, duration, amount_rub, timestamp FROM stars_logs").fetchall()
    return [{"user_id": row[0], "stars_amount": row[1], "duration": row[2], "amount_rub": row[3], "timestamp": row[4]} for row in rows]

def save_stars_log(user_id: int, stars_amount: int, duration: int, amount: int):
    timestamp = datetime.now().isoformat()
    cursor.execute("INSERT INTO stars_logs (user_id, stars_amount, duration, amount_rub, timestamp) VALUES (?, ?, ?, ?, ?)",
                   (user_id, stars_amount, duration, amount, timestamp))
    conn.commit()