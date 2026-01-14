from flask import Flask, jsonify, request, send_from_directory
import os
import csv

app = Flask(__name__)

@app.route('/')
def serve_dashboard():
    return send_from_directory('.', 'dashboard.html')

@app.route('/api/attendance')
def get_attendance_data():
    month_or_date = request.args.get('view', 'all')  # example: 07-2025 or 01-07-2025
    folder = 'attendance_data'
    students = {}
    total_classes = 0

    for file in os.listdir(folder):
        if not file.endswith('.csv'):
            continue
        if month_or_date != 'all' and month_or_date not in file:
            continue

        total_classes += 1
        path = os.path.join(folder, file)
        with open(path, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # skip header
            for row in reader:
                name = row[0]
                students.setdefault(name, {"attended": 0, "dates": []})
                students[name]["attended"] += 1
                students[name]["dates"].append(file.replace('.csv', ''))

    data = []
    for name, info in students.items():
        for date in info["dates"]:
            data.append({
                "name": name,
                "date": date,
                "status": "Present",
                "total": total_classes,
                "attended": info["attended"]
            })

    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True)
