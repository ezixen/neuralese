#!/usr/bin/env python3
"""
Anti-looping system for neuralese project.

Tracks steps, detects loops, and prevents repeated work.
Logs steps to SQLite database and detects when the same actions are repeated.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = Path(__file__).parent / "loop_detection.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS loop_detection_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    step_number INTEGER,
    action_description TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT,
    details TEXT
);

CREATE TABLE IF NOT EXISTS subtask_tracker (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subtask_id TEXT UNIQUE,
    description TEXT,
    status TEXT DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    parent_task TEXT,
    retry_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS loop_check_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    check_number INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    steps_since_last_check INTEGER,
    loop_detected BOOLEAN,
    loop_details TEXT,
    action_taken TEXT
);
"""

DB_SCHEMA = """
CREATE TABLE IF NOT EXISTS loop_detection_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    step_number INTEGER,
    action_description TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT,
    details TEXT
);

CREATE TABLE IF NOT EXISTS subtask_tracker (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subtask_id TEXT UNIQUE,
    description TEXT,
    status TEXT DEFAULT 'pending',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    parent_task TEXT,
    retry_count INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS loop_check_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    check_number INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    steps_since_last_check INTEGER,
    loop_detected BOOLEAN,
    loop_details TEXT,
    action_taken TEXT
);
"""


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_db()
    conn.executescript(DB_SCHEMA)
    conn.commit()


def log_step(action_description: str, status: str, details: str = "") -> int:
    """Log a step in the loop detection log."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO loop_detection_log (step_number, action_description, status, details) VALUES (?, ?, ?, ?)",
        (get_next_step_number(), action_description, status, details)
    )
    conn.commit()
    return cursor.lastrowid


def get_next_step_number() -> int:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(MAX(step_number), 0) + 1 FROM loop_detection_log")
    return cursor.fetchone()[0]


def log_step_update(step_id: int, status: str, details: str = "") -> None:
    """Update a step's status."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE loop_detection_log SET status = ?, details = ? WHERE id = ?",
        (status, details, step_id)
    )
    conn.commit()


def add_subtask(subtask_id: str, description: str, parent_task: str = "") -> None:
    """Add a subtask to the tracker."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO subtask_tracker (subtask_id, description, parent_task, status) VALUES (?, ?, ?, 'pending')",
        (subtask_id, description, parent_task)
    )
    conn.commit()


def update_subtask_status(subtask_id: str, status: str) -> None:
    """Update subtask status."""
    conn = get_db()
    cursor = conn.cursor()
    if status == "completed":
        cursor.execute(
            "UPDATE subtask_tracker SET status = ?, completed_at = CURRENT_TIMESTAMP WHERE subtask_id = ?",
            (status, subtask_id)
        )
    else:
        cursor.execute(
            "UPDATE subtask_tracker SET status = ? WHERE subtask_id = ?",
            (status, subtask_id)
        )
    conn.commit()


def get_subtask_status(subtask_id: str) -> str | None:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status FROM subtask_tracker WHERE subtask_id = ?", (subtask_id,))
    row = cursor.fetchone()
    return row[0] if row else None


def get_all_subtasks() -> list[dict]:
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT subtask_id, description, status, created_at, completed_at FROM subtask_tracker ORDER BY created_at")
    return [dict(row) for row in cursor.fetchall()]


def log_loop_check(steps_since_last_check: int, loop_detected: bool, loop_details: str, action_taken: str) -> int:
    """Log a loop check."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COALESCE(MAX(check_number), 0) + 1 FROM loop_check_log"
    )
    check_number = cursor.fetchone()[0]
    cursor.execute(
        "INSERT INTO loop_check_log (check_number, steps_since_last_check, loop_detected, loop_details, action_taken) VALUES (?, ?, ?, ?, ?)",
        (cursor.fetchone()[0], 1, 0, "", "")
    )
    # Actually get the check number first
    cursor.execute("SELECT COALESCE(MAX(check_number), 0) + 1 FROM loop_check_log")
    check_number = cursor.fetchone()[0]
    cursor.execute(
        "INSERT INTO loop_check_log (check_number, steps_since_last_check, loop_detected, loop_details, action_taken) VALUES (?, ?, ?, ?, ?)",
        (check_number, 1, 0, "", "")
    )
    conn.commit()
    return check_number


def check_for_loops() -> tuple[bool, str]:
    """Check for loops in recent activity."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Check for duplicate loop checks (same details repeated)
    cursor.execute("""
        SELECT check_number, loop_details, COUNT(*) as count
        FROM loop_check_log
        WHERE loop_details != ''
        GROUP BY loop_details
        HAVING count > 1
    """)
    duplicates = cursor.fetchall()
    
    if duplicates:
        details = "; ".join([f"Check {d['check_number']}: {d['loop_details']} (x{d['count']})" for d in duplicates])
        return True, f"Duplicate loop checks detected: {details}"
    
    # Check for repeated step patterns
    cursor.execute("""
        SELECT action_description, COUNT(*) as count
        FROM loop_detection_log
        WHERE status = 'completed'
        GROUP BY action_description
        HAVING count > 2
    """)
    repeated_steps = cursor.fetchall()
    
    if repeated_steps:
        details = "; ".join([f"{r['action_description']} (x{r['count']})" for r in repeated_steps])
        return True, f"Repeated steps detected: {details}"
    
    return False, "No loops detected"


def log_loop_check(steps_since_last_check: int, loop_detected: bool, loop_details: str, action_taken: str) -> int:
    """Log a loop check."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COALESCE(MAX(check_number), 0) + 1 FROM loop_check_log")
    check_number = cursor.fetchone()[0]
    cursor.execute(
        "INSERT INTO loop_check_log (check_number, steps_since_last_check, loop_detected, loop_details, action_taken) VALUES (?, ?, ?, ?, ?)",
        (check_number, 1, 0, "", "")
    )
    conn.commit()
    return check_number


def check_for_loops() -> tuple[bool, str]:
    """Check for loops in recent activity."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Check for duplicate loop checks (same details repeated)
    cursor.execute("""
        SELECT check_number, loop_details, COUNT(*) as count
        FROM loop_check_log
        WHERE loop_details != ''
        GROUP BY loop_details
        HAVING count > 1
    """)
    duplicates = cursor.fetchall()
    
    if duplicates:
        details = "; ".join([f"Check {d['check_number']}: {d['loop_details']} (x{d['count']})" for d in duplicates])
        return True, f"Duplicate loop checks detected: {details}"
    
    # Check for repeated step patterns
    cursor.execute("""
        SELECT action_description, COUNT(*) as count
        FROM loop_detection_log
        WHERE status = 'completed'
        GROUP BY action_description
        HAVING count > 2
    """)
    repeated_steps = cursor.fetchall()
    
    if repeated_steps:
        details = "; ".join([f"{r['action_description']} (x{r['count']})" for r in repeated_steps])
        return True, f"Repeated steps detected: {details}"
    
    return False, "No loops detected"


def main():
    parser = argparse.ArgumentParser(description="Anti-looping system for neuralese project")
    parser.add_argument("--init", action="store_true", help="Initialize database")
    parser.add_argument("--log-step", help="Log a step")
    parser.add_argument("--status", help="Status for step (in_progress/completed/blocked)")
    parser.add_argument("--details", default="", help="Details for step")
    parser.add_argument("--check-loop", action="store_true", help="Check for loops")
    parser.add_argument("--log-check", action="store_true", help="Log a loop check")
    parser.add_argument("--steps", type=int, default=1, help="Steps since last check")
    parser.add_argument("--loop-details", default="", help="Details for loop check")
    parser.add_argument("--action-taken", default="", help="Action taken")
    parser.add_argument("--add-subtask", help="Add subtask")
    parser.add_argument("--subtask-desc", default="", help="Subtask description")
    parser.add_argument("--subtask-id", help="Subtask ID to update")
    parser.add_argument("--subtask-status", help="Update subtask status")
    parser.add_argument("--list-subtasks", action="store_true", help="List all subtasks")
    args = parser.parse_args()
    
    if args.init:
        init_db()
        print("Database initialized")
        return
    
    if args.log_step:
        step_id = log_step(args.log_step, args.status or "in_progress", args.details)
        print(f"Logged step {args.log_step} with ID {args.status}")
        return
    
    if args.check_loop:
        loop_detected, details = check_for_loops()
        if args.log_check:
            log_loop_check(1, loop_detected, args.loop_details or "Manual check", args.action_taken or "Manual check")
        if loop_detected:
            print(f"LOOP DETECTED: {details}")
        else:
            print("No loops detected")
        return
    
    if args.add_subtask:
        add_subtask(args.add_subtask, args.subtask_desc)
        print(f"Added subtask: {args.add_subtask}")
        return
    
    if args.subtask_status:
        update_subtask_status(args.subtask_id, args.subtask_status)
        print(f"Updated subtask {args.subtask_id} to {args.subtask_status}")
        return
    
    if args.list_subtasks:
        subtasks = get_all_subtasks()
        for st in subtasks:
            print(f"  {st['subtask_id']}: {st['description']} [{st['status']}]")
        return
    
    print("No action specified. Use --help for options.")


if __name__ == "__main__":
    main()