# dashboard.py
import os, csv

def get_attendance_summary():
    summary = {}
    total_days = 0

    for file in os.listdir("logs"):
        if file.endswith(".csv"):
            total_days += 1
            with open(f"logs/{file}") as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    name = row[0]
                    summary.setdefault(name, 0)
                    summary[name] += 1

    return {name: {"present": days, "absent": total_days - days, "total": total_days}
            for name, days in summary.items()}
