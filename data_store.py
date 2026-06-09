import os
import sqlite3
import random
import math
import time
import threading
from datetime import datetime, timedelta, timezone

DB_FILE = 'pi_simulator.db'

TAG_CONFIGS = {
    'Houston.B-210.Temperature': {'base': 150.0, 'amp': 20.0, 'noise': 2.0, 'period_h': 4.0},
    'Houston.B-210.Pressure': {'base': 90.0, 'amp': 10.0, 'noise': 1.0, 'period_h': 2.0},
    'Houston.B-210.SteamFlow': {'base': 35000.0, 'amp': 4000.0, 'noise': 500.0, 'period_h': 6.0},
    'Houston.C-110.RPM': {'base': 2800.0, 'amp': 300.0, 'noise': 20.0, 'period_h': 3.0},
    'Houston.C-110.Vibration': {'base': 2.5, 'amp': 0.8, 'noise': 0.15, 'period_h': 1.5},
    'Houston.E-100.InletTemp': {'base': 115.0, 'amp': 15.0, 'noise': 1.5, 'period_h': 5.0},
    'Houston.E-100.OutletTemp': {'base': 55.0, 'amp': 8.0, 'noise': 0.8, 'period_h': 5.0},
    
    'Oakland.B-220.Temperature': {'base': 145.0, 'amp': 18.0, 'noise': 1.8, 'period_h': 4.0},
    'Oakland.B-220.Pressure': {'base': 85.0, 'amp': 8.0, 'noise': 0.9, 'period_h': 2.0},
    'Oakland.B-220.SteamFlow': {'base': 32000.0, 'amp': 3500.0, 'noise': 400.0, 'period_h': 6.0},
    'Oakland.C-120.RPM': {'base': 2700.0, 'amp': 250.0, 'noise': 18.0, 'period_h': 3.0},
    'Oakland.C-120.Vibration': {'base': 2.2, 'amp': 0.7, 'noise': 0.12, 'period_h': 1.5},
    'Oakland.E-110.InletTemp': {'base': 110.0, 'amp': 12.0, 'noise': 1.2, 'period_h': 5.0},
    'Oakland.E-110.OutletTemp': {'base': 52.0, 'amp': 7.0, 'noise': 0.7, 'period_h': 5.0},
}

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tag_data (
            tag_name TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            value REAL NOT NULL,
            good INTEGER NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_tag_timestamp 
        ON tag_data (tag_name, timestamp)
    ''')
    conn.commit()
    conn.close()

def generate_value_for_time(tag_name, dt):
    config = TAG_CONFIGS.get(tag_name)
    if not config:
        return 0.0
        
    # Use time to create a continuous, realistic sine wave pattern
    epoch = datetime(2026, 1, 1, tzinfo=timezone.utc)
    seconds_since_epoch = (dt - epoch).total_seconds()
    hours_since_epoch = seconds_since_epoch / 3600.0
    
    # Sine wave cycle
    cycle_val = math.sin((hours_since_epoch / config['period_h']) * 2.0 * math.pi)
    
    # Seed based on timestamp to ensure reproducibility if needed
    random.seed(int(seconds_since_epoch) + hash(tag_name) % 100000)
    noise_val = random.uniform(-config['noise'], config['noise'])
    
    value = config['base'] + (config['amp'] * cycle_val) + noise_val
    return round(value, 3)

def pre_populate_history():
    """
    Pre-populates the database with 24 hours of data at 15-second intervals
    if the database has no data or very little data.
    """
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check current row count
    cursor.execute("SELECT COUNT(*) FROM tag_data")
    count = cursor.fetchone()[0]
    
    # We expect 24 * 60 * 4 = 5760 points per tag. For 14 tags, that is 80640 rows.
    # If the database has fewer than 50000 rows, let's pre-populate.
    if count < 50000:
        print("Clearing old data and pre-populating 24 hours of 15-second interval tag data...")
        cursor.execute("DELETE FROM tag_data")
        conn.commit()
        
        now = datetime.now(timezone.utc)
        # Align to 15-second block
        now = now.replace(second=(now.second // 15) * 15, microsecond=0)
        start_time = now - timedelta(hours=24)
        
        # We write in batches to speed up
        batch_data = []
        current_time = start_time
        
        while current_time <= now:
            ts_str = current_time.isoformat()
            for tag_name in TAG_CONFIGS.keys():
                val = generate_value_for_time(tag_name, current_time)
                batch_data.append((tag_name, ts_str, val, 1))
            current_time += timedelta(seconds=15)
            
        cursor.executemany(
            "INSERT INTO tag_data (tag_name, timestamp, value, good) VALUES (?, ?, ?, ?)",
            batch_data
        )
        conn.commit()
        print(f"Pre-populated {len(batch_data)} historical data points.")
        
    conn.close()

def get_current_value(tag_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT timestamp, value, good 
        FROM tag_data 
        WHERE tag_name = ? 
        ORDER BY timestamp DESC 
        LIMIT 1
    ''', (tag_name,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return {
            'timestamp': datetime.fromisoformat(row['timestamp']),
            'value': row['value'],
            'good': bool(row['good'])
        }
    else:
        # Fallback to current time if database has no rows
        now = datetime.now(timezone.utc)
        return {
            'timestamp': now,
            'value': generate_value_for_time(tag_name, now),
            'good': True
        }

def get_recorded_values(tag_name, start_time, end_time):
    """
    Retrieves recorded values for a tag between start_time and end_time (inclusive).
    Also queries the single closest point before start_time and the single closest
    point after end_time to enable perfect boundary interpolation.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    start_str = start_time.isoformat()
    end_str = end_time.isoformat()
    
    # Query main range
    cursor.execute('''
        SELECT timestamp, value, good 
        FROM tag_data 
        WHERE tag_name = ? AND timestamp >= ? AND timestamp <= ? 
        ORDER BY timestamp ASC
    ''', (tag_name, start_str, end_str))
    rows = cursor.fetchall()
    
    points = []
    for r in rows:
        points.append({
            'timestamp': datetime.fromisoformat(r['timestamp']),
            'value': r['value'],
            'good': bool(r['good'])
        })
        
    # Query point before start_time
    cursor.execute('''
        SELECT timestamp, value, good 
        FROM tag_data 
        WHERE tag_name = ? AND timestamp < ? 
        ORDER BY timestamp DESC 
        LIMIT 1
    ''', (tag_name, start_str))
    row_before = cursor.fetchone()
    if row_before:
        points.insert(0, {
            'timestamp': datetime.fromisoformat(row_before['timestamp']),
            'value': row_before['value'],
            'good': bool(row_before['good'])
        })
        
    # Query point after end_time
    cursor.execute('''
        SELECT timestamp, value, good 
        FROM tag_data 
        WHERE tag_name = ? AND timestamp > ? 
        ORDER BY timestamp ASC 
        LIMIT 1
    ''', (tag_name, end_str))
    row_after = cursor.fetchone()
    if row_after:
        points.append({
            'timestamp': datetime.fromisoformat(row_after['timestamp']),
            'value': row_after['value'],
            'good': bool(row_after['good'])
        })
        
    conn.close()
    
    # Deduplicate in case overlapping occurs
    seen = set()
    deduped_points = []
    for p in points:
        ts_str = p['timestamp'].isoformat()
        if ts_str not in seen:
            seen.add(ts_str)
            deduped_points.append(p)
            
    # Return sorted by timestamp
    deduped_points.sort(key=lambda x: x['timestamp'])
    return deduped_points

def insert_current_values():
    now = datetime.now(timezone.utc)
    # Truncate to the nearest 15 seconds to align nicely
    second_block = (now.second // 15) * 15
    now = now.replace(second=second_block, microsecond=0)
    ts_str = now.isoformat()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    for tag_name in TAG_CONFIGS.keys():
        val = generate_value_for_time(tag_name, now)
        # Check if we already have this exact timestamp to avoid duplicates
        cursor.execute('''
            SELECT 1 FROM tag_data 
            WHERE tag_name = ? AND timestamp = ?
        ''', (tag_name, ts_str))
        if not cursor.fetchone():
            cursor.execute('''
                INSERT INTO tag_data (tag_name, timestamp, value, good) 
                VALUES (?, ?, ?, ?)
            ''', (tag_name, ts_str, val, 1))
            
    conn.commit()
    conn.close()

def _generator_thread_loop():
    print("Background tag data generator thread started.")
    last_block_time_str = ""
    while True:
        try:
            now = datetime.now(timezone.utc)
            second_block = (now.second // 15) * 15
            block_time = now.replace(second=second_block, microsecond=0)
            block_time_str = block_time.isoformat()
            
            if block_time_str != last_block_time_str:
                insert_current_values()
                last_block_time_str = block_time_str
        except Exception as e:
            print(f"Error in background data generator: {e}")
        time.sleep(1)

def start_generator_thread():
    t = threading.Thread(target=_generator_thread_loop, daemon=True)
    t.start()
    return t

if __name__ == '__main__':
    pre_populate_history()
    insert_current_values()
    print("Current Temperature:", get_current_value('Houston.B-210.Temperature'))
