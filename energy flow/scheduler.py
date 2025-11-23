import os
import json
from datetime import datetime, timedelta
from collections import defaultdict
from statistics import mean

# path to tasks file (adjust if you store tasks elsewhere)
TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

def load_json(path):
    """Load JSON from a file and return an empty dict on error/missing file."""
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def get_current_estimated_energy():
    """
    Estimate the user's current energy level.
    This is a placeholder implementation — replace with your logic or sensor input.
    """
    # Simple placeholder returning a fixed value; replace with real logic if available
    return 3

#==================== SMART SCHEDULER ====================
def calculate_task_score(task, current_energy, patterns):
    """Calculate priority score for a task"""
    deadline_date = datetime.strptime(task["deadline"], "%Y-%m-%d")
    days_left = (deadline_date - datetime.now()).days
    def get_current_estimated_energy():
        """
        Estimate the user's current energy level.
        This is a placeholder implementation. Replace with your logic.
        """
        return 3  

    current_time = datetime.now()
    print(f"\n🕐 Current Time: {current_time.strftime('%I:%M %p')}")
    
    current_energy = get_current_estimated_energy()
    print(f"⚡ Your Current Energy: {current_energy}/5")

def analyze_energy_patterns(log_file='energy_logs.json'):
    """Analyze past energy logs and return average energy per hour as a dict {hour: avg_energy}."""
    # Expecting a JSON file like: [{ "timestamp": "2025-01-01T09:30:00", "energy": 3 }, ...]
    if not os.path.exists(log_file):
        return {}
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            logs = json.load(f)
    except Exception:
        return {}
    hourly = defaultdict(list)
    current_time = datetime.now()
    print(f"\n🕐 Current Time: {current_time.strftime('%I:%M %p')}")
    
    
  
def get_recommendations():
    """Get smart task recommendations"""
    print("\n" + "="*50)
    print("🎯 YOUR SMART TASK RECOMMENDATIONS")
    print("="*50)
    
    current_time = datetime.now()
    print(f"\n🕐 Current Time: {current_time.strftime('%I:%M %p')}")
    1
    
    def get_current_estimated_energy():
        """
        Estimate the user's current energy level.
        This is a placeholder implementation. Replace with your logic.
        """
        return 3
    current_energy = get_current_estimated_energy()
    print(f"⚡ Your Current Energy: {current_energy}/5")

    patterns = analyze_energy_patterns()
    
    data = load_json(TASKS_FILE)
    tasks = data.get("tasks", [])
    
    if not tasks:
        print("\n✨ No tasks to recommend! Add some tasks first.")
        return
    
    scored_tasks = []
    for task in tasks:
        score = calculate_task_score(task, current_energy, patterns)
        scored_tasks.append((score, task))
    
    scored_tasks.sort(reverse=True, key=lambda x: x[0])
    
    print("\n" + "="*50)
    print("🏆 TOP RECOMMENDATIONS FOR NOW:")
    print("="*50)
    
    for i, (score, task) in enumerate(scored_tasks[:5], 1):
        deadline_date = datetime.strptime(task["deadline"], "%Y-%m-%d")
        days_left = (deadline_date - datetime.now()).days
        
        match_percentage = min(100, int((score/15) * 100))
        
        priority_symbol = {"high": "🔴", "medium": "🟡", "low": "🟢"}
        symbol = priority_symbol.get(task["priority"], "⚪")
        
        print(f"\n{i}. {symbol} [{task['priority'].upper()}] {task['name']}")
        print(f"   Type: {task['type']} | Energy Required: {task['energy_required']}/5")
        print(f"   Match Score: {match_percentage}% | Deadline: {days_left} days")
        
        if abs(current_energy - task["energy_required"]) <= 1:
            print(f"   💡 Perfect match! Your energy aligns well.")
        elif task["energy_required"] > current_energy:
            print(f"   ⚠️  Challenging - Consider this when energy increases")
        else:
            print(f"   ✅ Good fit for current energy level")

def predict_best_time():
    """Predict best time for a specific task type"""
    print("\n" + "="*50)
    print("🔮 BEST TIME PREDICTOR")
    print("="*50)
    
    patterns = analyze_energy_patterns()
    if not patterns:
        print("\n⚠️  Need more energy logs to make predictions.")
        print("Log your energy a few times throughout the day!")
        return
    
    print("\nTask Energy Requirements:")
    print("1. Very Low (1/5) - Quick, simple tasks")
    print("2. Low (2/5) - Routine work")
    print("3. Moderate (3/5) - Regular tasks")
    print("4. High (4/5) - Complex work")
    print("5. Very High (5/5) - Peak performance needed")
    
    try:
        energy_req = int(input("\nEnter task energy requirement (1-5): "))
        if energy_req < 1 or energy_req > 5:
            energy_req = 3
    except:
        energy_req = 3
    
    suitable_hours = []
    for hour, avg_energy in patterns.items():
        if abs(avg_energy - energy_req) <= 1:
            suitable_hours.append((hour, avg_energy))
    
    suitable_hours.sort(key=lambda x: abs(x[1] - energy_req))
    
    print(f"\n🎯 BEST TIMES FOR ENERGY LEVEL {energy_req}/5:")
    print("="*50)
    
    if suitable_hours:
        for hour, energy in suitable_hours[:3]:
            time_str = datetime.strptime(f"{hour}:00", "%H:%M").strftime("%I:00 %p")
            match_quality = "Excellent" if abs(energy - energy_req) < 0.5 else "Good"
            print(f"⏰ {time_str} (Avg energy: {energy:.1f}/5) - {match_quality} match")
    else:
        print("\n⚠️  No clear patterns yet. Keep logging your energy!")
