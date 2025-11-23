import os
import json
from datetime import datetime, timedelta
from collections import defaultdict
from statistics import mean


# Path to the JSON file that stores energy logs
ENERGY_FILE = os.path.join(os.path.expanduser("~"), "energy_logs.json")

def load_json(path):
    """Load JSON data from path, return default structure if file missing or invalid."""
    if not os.path.exists(path):
        return {"logs": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {"logs": []}

def save_json(path, data):
    """Save JSON data to path."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ==================== ENERGY TRACKER ====================
def log_energy():
    """Log current energy level"""
    print("\n" + "="*50)
    print("⚡ LOG YOUR ENERGY LEVEL")
    print("="*50)
    print("1 = Very Low (Exhausted)")
    print("2 = Low (Tired)")
    print("3 = Moderate (Okay)")
    print("4 = High (Energized)")
    print("5 = Very High (Peak Performance)")
    
    try:
        energy = int(input("\nYour current energy level (1-5): "))
        if energy < 1 or energy > 5:
            print("❌ Please enter a number between 1 and 5")
            return
        
        note = input("Optional note (press Enter to skip): ").strip()
        
        data = load_json(ENERGY_FILE)
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "energy_level": energy,
            "note": note if note else ""
        }
        data["logs"].append(log_entry)
        save_json(ENERGY_FILE, data)
        
        print(f"\n✅ Energy level {energy}/5 logged successfully!")
        print(f"📅 Time: {datetime.now().strftime('%I:%M %p')}")
        
    except ValueError:
        print("❌ Invalid input. Please enter a number.")

def view_energy_history():
    """Display recent energy logs"""
    print("\n" + "="*50)
    print("📊 YOUR RECENT ENERGY LOGS")
    print("="*50)
    
    data = load_json(ENERGY_FILE)
    logs = data.get("logs", [])
    
    if not logs:
        print("\n⚠️  No energy logs yet. Start logging to see patterns!")
        return
    
    recent = logs[-10:]
    recent.reverse()
    
    for log in recent:
        dt = datetime.fromisoformat(log["timestamp"])
        energy_bars = "█" * log["energy_level"] + "░" * (5 - log["energy_level"])
        print(f"\n{dt.strftime('%b %d, %I:%M %p')} | {energy_bars} {log['energy_level']}/5")
        if log.get("note"):
            print(f"  Note: {log['note']}")

def analyze_energy_patterns():
    """Analyze energy patterns by hour"""
    data = load_json(ENERGY_FILE)
    logs = data.get("logs", [])
    
    if len(logs) < 3:
        return None
    
    hourly_energy = defaultdict(list)
    
    for log in logs:
        dt = datetime.fromisoformat(log["timestamp"])
        hour = dt.hour
        hourly_energy[hour].append(log["energy_level"])
    
    hourly_avg = {}
    for hour, energies in hourly_energy.items():
        hourly_avg[hour] = mean(energies)
    
    return hourly_avg

def get_current_estimated_energy():
    """Estimate current energy based on patterns"""
    patterns = analyze_energy_patterns()
    if not patterns:
        return 3
    
    current_hour = datetime.now().hour
    if current_hour in patterns:
        return round(patterns[current_hour])
    
    data = load_json(ENERGY_FILE)
    logs = data.get("logs", [])
    if logs:
        return round(mean([log["energy_level"] for log in logs[-5:]]))
    
    return 3
