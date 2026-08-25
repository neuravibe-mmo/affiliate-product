#!/usr/bin/env python3
import glob
import sqlite3
from pathlib import Path

db_path = "data/verified_creator_intelligence.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Get all real physical mp4 IDs
real_mp4_ids = [Path(p).stem for p in glob.glob("data/raw_videos/*.mp4")]
print(f"Physical MP4 files found on disk: {len(real_mp4_ids)}")

# Delete any video not in real_mp4_ids
cur.execute("PRAGMA foreign_keys = ON;")
placeholders = ','.join(['?'] * len(real_mp4_ids))
cur.execute(f"DELETE FROM videos WHERE video_id NOT IN ({placeholders})", real_mp4_ids)
conn.commit()

# Check remaining count
cur.execute("SELECT COUNT(*) FROM videos")
remaining = cur.fetchone()[0]
print(f"Remaining verified videos in SQLite: {remaining}")

# Check remaining creators
cur.execute("DELETE FROM creators WHERE handle NOT IN (SELECT DISTINCT creator_handle FROM videos)")
conn.commit()
cur.execute("SELECT COUNT(*) FROM creators")
c_remaining = cur.fetchone()[0]
print(f"Remaining verified creators in SQLite: {c_remaining}")

conn.close()
