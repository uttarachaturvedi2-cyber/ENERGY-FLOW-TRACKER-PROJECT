import os
import sys
import json
from datetime import datetime, timedelta
from collections import defaultdict
from statistics import mean
from energy_tracker import log_energy, view_energy_history, analyze_energy_patterns 
from task_manager import add_task, list_tasks, complete_task, delete_task
from scheduler import get_recommendations, predict_best_time, calculate_task_score


# ==================== FILE SETUP ====================
PROJECT_DIR = "EnergyFlow"
DATA_DIR = os.path.join(PROJECT_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

ENERGY_FILE = os.path.join(DATA_DIR, "energy_logs.json")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")
COMPLETED_FILE = os.path.join(DATA_DIR, "completed.json")

def init_files():
    """Initialize JSON files if they don't exist"""
    if not os.path.exists(ENERGY_FILE):
        save_json(ENERGY_FILE, {"logs": []})
    if not os.path.exists(TASKS_FILE):
        save_json(TASKS_FILE, {"tasks": [], "next_id": 1})
    if not os.path.exists(COMPLETED_FILE):
        save_json(COMPLETED_FILE, {"completed": []})

def load_json(filepath):
    """Load data from JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_json(filepath, data):
    """Save data to JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)
# ==================== REPORTS ====================
def generate_weekly_report():
    """Generate comprehensive weekly report"""
    print("\n" + "="*50)
    print("📊 YOUR WEEKLY ENERGY & PRODUCTIVITY REPORT")
    print("="*50)
    
    week_ago = datetime.now() - timedelta(days=7)
    
    energy_data = load_json(ENERGY_FILE)
    logs = energy_data.get("logs", [])
    
    recent_logs = [log for log in logs 
                   if datetime.fromisoformat(log["timestamp"]) > week_ago]
    
    if not recent_logs:
        print("\n⚠️  Not enough data for weekly report.")
        print("Keep logging your energy throughout the week!")
        return
    
    print(f"\n📅 Report Period: {week_ago.strftime('%b %d')} - {datetime.now().strftime('%b %d, %Y')}")
    print(f"📊 Total Energy Logs: {len(recent_logs)}")
    
    patterns = analyze_energy_patterns()
    if patterns:
        sorted_hours = sorted(patterns.items(), key=lambda x: x[1], reverse=True)
        
        print("\n🔥 PEAK PRODUCTIVITY HOURS:")
        for hour, energy in sorted_hours[:3]:
            if energy >= 3.5:
                time_str = datetime.strptime(f"{hour}:00", "%H:%M").strftime("%I:00 %p")
                bars = "█" * int(energy) + "░" * (5 - int(energy))
                print(f"   {time_str}: {bars} ({energy:.1f}/5) ⭐")
        
        print("\n😴 LOW ENERGY PERIODS:")
        for hour, energy in reversed(sorted_hours[-3:]):
            if energy <= 3:
                time_str = datetime.strptime(f"{hour}:00", "%H:%M").strftime("%I:00 %p")
                bars = "█" * int(energy) + "░" * (5 - int(energy))
                print(f"   {time_str}: {bars} ({energy:.1f}/5)")
    
    completed_data = load_json(COMPLETED_FILE)
    completed = completed_data.get("completed", [])
    recent_completed = [task for task in completed 
                        if datetime.fromisoformat(task["completed_at"]) > week_ago]
    
    print(f"\n✅ TASKS COMPLETED: {len(recent_completed)}")
    
    if recent_completed:
        high_energy = sum(1 for task in recent_completed if task["energy_required"] >= 4)
        low_energy = len(recent_completed) - high_energy
        
        print(f"   High-energy tasks: {high_energy}")
        print(f"   Low-energy tasks: {low_energy}")
    
    if len(recent_logs) >= 5:
        avg_energy = mean([log["energy_level"] for log in recent_logs])
        print(f"\n📈 AVERAGE ENERGY: {avg_energy:.1f}/5")
        
        if avg_energy >= 4:
            print("   💪 Excellent! You're maintaining high energy.")
        elif avg_energy >= 3:
            print("   👍 Good balance of energy levels.")
        else:
            print("   ⚠️  Consider more rest or energy-boosting activities.")
    
    print("\n💡 PERSONALIZED INSIGHTS:")
    if patterns:
        best_hour = max(patterns.items(), key=lambda x: x[1])[0]
        best_time = datetime.strptime(f"{best_hour}:00", "%H:%M").strftime("%I:00 %p")
        print(f"   • Your peak time is around {best_time}")
        print(f"   • Schedule important tasks during this window")
        
        if len(recent_completed) > 0:
            print(f"   • You completed {len(recent_completed)} tasks this week!")
            print(f"   • Keep up the momentum!")
    
    pending_data = load_json(TASKS_FILE)
    pending = pending_data.get("tasks", [])
    urgent = sum(1 for task in pending 
                 if (datetime.strptime(task["deadline"], "%Y-%m-%d") - datetime.now()).days <= 3)
    
    if urgent > 0:
        print(f"\n⚠️  ATTENTION: {urgent} task(s) due within 3 days!")

# ==================== MAIN MENU ====================
def display_menu():
    """Display main menu"""
    print("\n" + "="*60)
    print("⚡ ENERGYFLOW - Smart Task Scheduler".center(60))
    print("="*60)
    print("\n📊 ENERGY MANAGEMENT:")
    print("  1. Log Energy Level")
    print("  2. View Energy History")
    print("  3. View Energy Patterns")
    
    print("\n📋 TASK MANAGEMENT:")
    print("  4. Add New Task")
    print("  5. View All Tasks")
    print("  6. Complete a Task")
    print("  7. Delete a Task")
    
    print("\n🎯 SMART FEATURES:")
    print("  8. Get 'Do Now' Recommendations")
    print("  9. Predict Best Time for Task")
    print("  10. Generate Weekly Report")
    
    print("\n  0. Exit")
    print("="*60)

def main():
    """Main program loop"""
    init_files()
    
    print("\n" + "="*60)
    print("🚀 Welcome to EnergyFlow!".center(60))
    print("="*60)
    print("\n💡 Tip: Log your energy 3-5 times daily for best results!")
    
    while True:
        display_menu()
        
        choice = input("\n👉 Choose an option (0-10): ").strip()
        
        if choice == "1":
            log_energy()
        elif choice == "2":
            view_energy_history()
        elif choice == "3":
            patterns = analyze_energy_patterns()
            if patterns:
                print("\n" + "="*50)
                print("📈 YOUR ENERGY PATTERNS")
                print("="*50)
                sorted_patterns = sorted(patterns.items())
                for hour, energy in sorted_patterns:
                    time_str = datetime.strptime(f"{hour}:00", "%H:%M").strftime("%I:00 %p")
                    bars = "█" * int(energy) + "░" * (5 - int(energy))
                    print(f"{time_str}: {bars} ({energy:.1f}/5)")
            else:
                print("\n⚠️  Not enough data yet. Log energy a few times!")
        elif choice == "4":
            add_task()
        elif choice == "5":
            list_tasks()
        elif choice == "6":
            complete_task()
        elif choice == "7":
            delete_task()
        elif choice == "8":
            get_recommendations()
        elif choice == "9":
            predict_best_time()
        elif choice == "10":
            generate_weekly_report()
        elif choice == "0":
            print("\n" + "="*60)
            print("👋 Thank you for using EnergyFlow!".center(60))
            print("💪 Stay productive and energized!".center(60))
            print("="*60 + "\n")
            break
        else:
            print("\n❌ Invalid option. Please choose 0-10.")
        
        input("\n📌 Press Enter to continue...")

if __name__ == "__main__":
    main()


def main():
    print("="*60)
    print("⚡ EnergyFlow Auto-Setup & Installer".center(60))
    print("="*60)
    
    # Get user's Desktop path
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    project_path = os.path.join(desktop, "EnergyFlow")
    
    print(f"\n📁 This will create EnergyFlow at:")
    print(f"   {project_path}")
    
    response = input("\nContinue? (y/n): ").lower().strip()
    
    if response != 'y':
        print("\n❌ Installation cancelled.")
        return
    
    # Create project directory
    os.makedirs(project_path, exist_ok=True)
    print(f"\n✅ Created folder: {project_path}")
    # Create main.py file
    main_file = os.path.join(project_path, "main.py")
    with open(main_file, 'w', encoding='utf-8') as f:
        # Write the current script's source to the new main.py so ENERGYFLOW_CODE is not required
        with open(__file__, 'r', encoding='utf-8') as src:
            f.write(src.read())
    
    print(f"✅ Created file: main.py")
    print(f"✅ Created file: main.py")
    
    # Create data directory
    data_dir = os.path.join(project_path, "data")
    os.makedirs(data_dir, exist_ok=True)
    print(f"✅ Created folder: data/")
    
    print("\n" + "="*60)
    print("🎉 Installation Complete!".center(60))
    print("="*60)
    
    print("\n📖 How to run EnergyFlow:")
    print("\nOption 1 - Double-click to run:")
    print(f"   1. Go to: {project_path}")
    print(f"   2. Double-click: main.py")
    
    print("\nOption 2 - Run from terminal:")
    if sys.platform == "win32":
        print(f"   cd {project_path}")
        print(f"   python main.py")
    else:
        print(f"   cd {project_path}")
        print(f"   python3 main.py")
    
    print("\n" + "="*60)
    
    # Ask if user wants to run now
    run_now = input("\n🚀 Would you like to run EnergyFlow now? (y/n): ").lower().strip()
    
    if run_now == 'y':
        print("\n" + "="*60)
        print("Starting EnergyFlow...".center(60))
        print("="*60 + "\n")
        
        # Change to project directory and run
        os.chdir(project_path)
        if sys.platform == "win32":
            os.system("python main.py")
        else:
            os.system("python3 main.py")
    else:
        print("\n👍 You can run it anytime from:")
        print(f"   {project_path}")
        print("\n💡 Just double-click main.py or run from terminal!")

if __name__ == "__main__":
    main()