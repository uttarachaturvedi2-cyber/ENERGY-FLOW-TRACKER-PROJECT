import os
import json
from datetime import datetime, timedelta
from collections import defaultdict
from statistics import mean

# Default storage files (stored alongside this script)
TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")
COMPLETED_FILE = os.path.join(os.path.dirname(__file__), "completed.json")

def load_json(path):
    """Load JSON from a file, initializing defaults if missing or corrupted."""
    # Initialize default content based on filename
    def default_for(p):
        if os.path.basename(p) == os.path.basename(TASKS_FILE):
            return {"tasks": [], "next_id": 1}
        return {"completed": []}

    if not os.path.exists(path):
        default = default_for(path)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2, ensure_ascii=False)
        return default

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, ValueError):
        # Reset corrupted file to default
        default = default_for(path)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=2, ensure_ascii=False)
        return default

def save_json(path, data):
    """Save Python object as JSON to a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ==================== TASK MANAGER ====================
def add_task():
    """Add a new task"""
    print("\n" + "="*50)
    print("➕ ADD NEW TASK")
    print("="*50)
    
    name = input("Task name: ").strip()
    if not name:
        print("❌ Task name cannot be empty")
        return
    
    print("\nTask Types:")
    print("1. Problem-solving (Complex thinking)")
    print("2. Study/Learning (Focus required)")
    print("3. Creative (Brainstorming, writing)")
    print("4. Routine (Simple, repetitive)")
    
    type_map = {
        "1": "problem-solving",
        "2": "study",
        "3": "creative",
        "4": "routine"
    }
    
    task_type_choice = input("\nSelect type (1-4): ")
    task_type = type_map.get(task_type_choice, "routine")
    
    try:
        energy_req = int(input("Energy required (1-5): "))
        if energy_req < 1 or energy_req > 5:
            energy_req = 3
    except:
        energy_req = 3
    
    try:
        days = int(input("Days until deadline: "))
        deadline = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
    except:
        deadline = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    priority_map = {"1": "high", "2": "medium", "3": "low"}
    priority_choice = input("Priority (1=High, 2=Medium, 3=Low): ")
    priority = priority_map.get(priority_choice, "medium")
    
    data = load_json(TASKS_FILE)
    task_id = data.get("next_id", 1)
    
    task = {
        "id": task_id,
        "name": name,
        "type": task_type,
        "deadline": deadline,
        "energy_required": energy_req,
        "priority": priority,
        "created": datetime.now().strftime("%Y-%m-%d")
    }
    
    data["tasks"].append(task)
    data["next_id"] = task_id + 1
    save_json(TASKS_FILE, data)
    
    print(f"\n✅ Task '{name}' added successfully!")
    print(f"🎯 Type: {task_type} | Energy: {energy_req}/5 | Priority: {priority}")

def list_tasks():
    """Display all pending tasks"""
    print("\n" + "="*50)
    print("📋 YOUR PENDING TASKS")
    print("="*50)
    
    data = load_json(TASKS_FILE)
    tasks = data.get("tasks", [])
    
    if not tasks:
        print("\n✨ No pending tasks! You're all caught up!")
        return
    
    for task in tasks:
        deadline_date = datetime.strptime(task["deadline"], "%Y-%m-%d")
        days_left = (deadline_date - datetime.now()).days
        
        priority_symbol = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        symbol = priority_symbol.get(task["priority"], "⚪")
        
        energy_bars = "⚡" * task["energy_required"]
        
        print(f"\n{symbol} Task #{task['id']}: {task['name']}")
        print(f"   Type: {task['type']} | Energy: {energy_bars} ({task['energy_required']}/5)")
        print(f"   Deadline: {days_left} days | Priority: {task['priority'].upper()}")

def complete_task():
    """Mark a task as complete"""
    list_tasks()
    
    try:
        task_id = int(input("\nEnter Task ID to complete: "))
    except:
        print("❌ Invalid Task ID")
        return
    
    data = load_json(TASKS_FILE)
    tasks = data.get("tasks", [])
    
    task_found = None
    for task in tasks:
        if task["id"] == task_id:
            task_found = task
            break
    
    if not task_found:
        print("❌ Task not found")
        return
    
    tasks.remove(task_found)
    data["tasks"] = tasks
    save_json(TASKS_FILE, data)
    
    completed_data = load_json(COMPLETED_FILE)
    task_found["completed_at"] = datetime.now().isoformat()
    completed_data["completed"].append(task_found)
    save_json(COMPLETED_FILE, completed_data)
    
    print(f"\n✅ Task '{task_found['name']}' marked as complete!")
    print("🎉 Great job!")

def delete_task():
    """Delete a task"""
    list_tasks()
    
    try:
        task_id = int(input("\nEnter Task ID to delete: "))
    except:
        print("❌ Invalid Task ID")
        return
    
    data = load_json(TASKS_FILE)
    tasks = data.get("tasks", [])
    
    initial_count = len(tasks)
    tasks = [t for t in tasks if t["id"] != task_id]
    
    if len(tasks) == initial_count:
        print("❌ Task not found")
        return
    
    data["tasks"] = tasks
    save_json(TASKS_FILE, data)
    print(f"\n✅ Task #{task_id} deleted successfully!")