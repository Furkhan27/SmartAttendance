from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file, flash
import csv
import os
import pandas as pd
from datetime import datetime
import subprocess
import face_recognition
import cv2
import numpy as np
from werkzeug.utils import secure_filename
from PIL import Image

app = Flask(__name__)
app.secret_key = 'your_secret_key'

STUDENT_CSV = 'students/students.csv'
ATTENDANCE_FOLDER = 'attendance_data'
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Configure upload folder
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('students', exist_ok=True)
os.makedirs(ATTENDANCE_FOLDER, exist_ok=True)

# --------- Utility Functions ---------

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_student_by_roll(roll):
    with open(STUDENT_CSV, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['roll'] == roll:
                return row
    return None

def process_uploaded_image(file_path, name, roll):
    """Process uploaded image for face recognition"""
    try:
        # Load the image
        image = face_recognition.load_image_file(file_path)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(image)
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        if not face_encodings:
            return False, "No face detected in the image"
        
        if len(face_encodings) > 1:
            return False, "Multiple faces detected. Please upload an image with only one face"
        
        # Create student folder
        folder_name = f"{roll}_{name.replace(' ', '_').lower()}"
        student_folder = os.path.join("students", folder_name)
        os.makedirs(student_folder, exist_ok=True)
        
        # Save the processed image
        filename = f"{folder_name}_0.jpg"
        filepath = os.path.join(student_folder, filename)
        
        # Convert PIL image to OpenCV format and save
        image_rgb = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        cv2.imwrite(filepath, image_rgb)
        
        # Add to CSV if not already present
        already_exists = False
        if os.path.exists(STUDENT_CSV):
            with open(STUDENT_CSV, "r") as f:
                for row in csv.reader(f):
                    if row and row[0] == roll:
                        already_exists = True
                        break
        
        if not already_exists:
            image_path_for_csv = os.path.join(folder_name, filename)
            with open(STUDENT_CSV, "a", newline="") as f:
                csv.writer(f).writerow([roll, name, image_path_for_csv])
        
        return True, "Face registered successfully"
        
    except Exception as e:
        return False, f"Error processing image: {str(e)}"

# Replace your current version of read_attendance_data() with this
def read_attendance_data():
    all_data = []
    if not os.path.exists(ATTENDANCE_FOLDER):
        os.makedirs(ATTENDANCE_FOLDER)
        return pd.DataFrame(columns=['date', 'name', 'roll', 'status', 'time'])

    for filename in os.listdir(ATTENDANCE_FOLDER):
        if filename.endswith('.csv'):
            filepath = os.path.join(ATTENDANCE_FOLDER, filename)
            try:
                df = pd.read_csv(filepath)

                # Standardize column names
                df.columns = df.columns.str.lower()

                # Rename legacy columns if needed
                if 'name' not in df.columns and 'Name' in df.columns:
                    df.rename(columns={'Name': 'name'}, inplace=True)
                if 'roll' not in df.columns and 'Roll' in df.columns:
                    df.rename(columns={'Roll': 'roll'}, inplace=True)
                if 'status' not in df.columns:
                    df['status'] = 'Present'
                if 'date' not in df.columns:
                    df['date'] = filename.replace('.csv', '')
                if 'time' not in df.columns:
                    df['time'] = ''

                # Reorder and keep only necessary columns
                df = df[['date', 'name', 'roll', 'status', 'time']]
                all_data.append(df)

            except Exception as e:
                print(f"Error reading {filename}: {e}")

    if all_data:
        return pd.concat(all_data, ignore_index=True)

    return pd.DataFrame(columns=['date', 'name', 'roll', 'status', 'time'])



# --------- Routes ---------

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        role = request.form['role']
        if role == 'admin':
            password = request.form['password']
            if password == 'admin':
                session['role'] = 'admin'
                return redirect(url_for('admin_home'))
            else:
                error = 'Invalid admin password.'
        elif role == 'student':
            roll = request.form['roll']
            if get_student_by_roll(roll):
                session['role'] = 'student'
                session['roll'] = roll
                return redirect(url_for('student_dashboard', roll=roll))
            else:
                error = 'Student not found.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/admin')
def admin_home():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin_home.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template("test_dashboard.html")

@app.route('/student/<roll>')
def student_dashboard(roll):
    if session.get('role') != 'student' or session.get('roll') != roll:
        return redirect(url_for('login'))
    student = get_student_by_roll(roll)
    if not student:
        return redirect(url_for('login'))
    return render_template('student.html', student=student)

# ✅ FIXED: Ensures keys in JSON are lowercase and consistent
@app.route('/get_attendance_json')
def get_attendance_json():
    try:
        df = read_attendance_data()
        df.columns = df.columns.str.lower()  # Ensure lowercase for frontend compatibility
        print(f"Returning {len(df)} records")
        return df.to_json(orient='records')
    except Exception as e:
        print(f"Error in get_attendance_json: {e}")
        return jsonify([])

# --------- Execute Scripts ---------

@app.route('/run_capture')
def run_capture():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))

    name = request.args.get('name')
    roll = request.args.get('roll')
    
    try:
        if name and roll:
            # Change to the correct directory and run capture.py
            subprocess.Popen(['python', 'capture.py', name, roll], 
                           cwd=os.path.dirname(os.path.abspath(__file__)))
        else:
            subprocess.Popen(['python', 'capture.py'], 
                           cwd=os.path.dirname(os.path.abspath(__file__)))
        print(f"Started capture for {name} ({roll})")
    except Exception as e:
        print(f"Error starting capture: {e}")
    
    return '', 204

@app.route('/run_attendance')
def run_attendance():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    try:
        # Change to the correct directory and run attendance.py
        subprocess.Popen(['python', 'attendance.py'], 
                        cwd=os.path.dirname(os.path.abspath(__file__)))
        print("Started attendance marking")
    except Exception as e:
        print(f"Error starting attendance: {e}")
    
    return '', 204

# --------- Export Features ---------

@app.route('/export/excel')
def export_excel():
    df = read_attendance_data()
    filename = f'Attendance_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    filepath = os.path.join('exports', filename)
    os.makedirs('exports', exist_ok=True)
    df.to_excel(filepath, index=False)
    return send_file(filepath, as_attachment=True)

@app.route('/export/pdf')
def export_pdf():
    import matplotlib.pyplot as plt
    from fpdf import FPDF

    df = read_attendance_data()
    filename = f'Attendance_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    filepath = os.path.join('exports', filename)
    os.makedirs('exports', exist_ok=True)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Attendance Report", ln=True, align='C')
    pdf.ln(10)

    for i, row in df.iterrows():
        line = f"{row['date']} - {row['name']} ({row['roll']}) - {row['status']}"
        pdf.cell(200, 10, txt=line, ln=True)

    pdf.output(filepath)
    return send_file(filepath, as_attachment=True)

# --------- New Image Upload Routes ---------

@app.route('/upload_face', methods=['POST'])
def upload_face():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file selected'})
    
    file = request.files['file']
    name = request.form.get('name', '').strip()
    roll = request.form.get('roll', '').strip()
    
    if file.filename == '' or not name or not roll:
        return jsonify({'success': False, 'message': 'Please provide file, name, and roll number'})
    
    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file type. Please upload PNG, JPG, JPEG, or GIF'})
    
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        success, message = process_uploaded_image(filepath, name, roll)
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify({'success': success, 'message': message})

@app.route('/recognize_faces', methods=['POST'])
def recognize_faces():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file selected'})
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'})
    
    if not allowed_file(file.filename):
        return jsonify({'success': False, 'message': 'Invalid file type'})
    
    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Load the image
        image = face_recognition.load_image_file(filepath)
        face_locations = face_recognition.face_locations(image)
        face_encodings = face_recognition.face_encodings(image, face_locations)
        
        if not face_encodings:
            os.remove(filepath)
            return jsonify({'success': False, 'message': 'No faces detected in the image'})
        
        # Load known faces
        known_face_encodings = []
        known_face_names = []
        known_face_rolls = []
        
        if os.path.exists(STUDENT_CSV):
            with open(STUDENT_CSV) as student_file:
                reader = csv.reader(student_file)
                for roll, name, filename in reader:
                    path = os.path.join("students", filename)
                    if os.path.exists(path):
                        known_image = face_recognition.load_image_file(path)
                        encodings = face_recognition.face_encodings(known_image)
                        if encodings:
                            known_face_encodings.append(encodings[0])
                            known_face_names.append(name)
                            known_face_rolls.append(roll)
        
        # Recognize faces
        recognized_faces = []
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(known_face_encodings, face_encoding)
            face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)
            
            if len(face_distances) > 0:
                best_match_index = np.argmin(face_distances)
                if matches[best_match_index]:
                    recognized_faces.append({
                        'name': known_face_names[best_match_index],
                        'roll': known_face_rolls[best_match_index]
                    })
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'success': True, 
            'message': f'Found {len(face_locations)} face(s), recognized {len(recognized_faces)}',
            'faces': recognized_faces
        })
        
    except Exception as e:
        try:
            os.remove(filepath)
        except:
            pass
        return jsonify({'success': False, 'message': f'Error processing image: {str(e)}'})

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    if session.get('role') != 'admin':
        return redirect(url_for('login'))
    
    try:
        data = request.get_json()
        name = data.get('name')
        roll = data.get('roll')
        date = data.get('date')
        time = data.get('time')
        status = data.get('status', 'Present')
        
        if not all([name, roll, date, time]):
            return jsonify({'success': False, 'message': 'Missing required fields'})
        
        # Create attendance record
        os.makedirs(ATTENDANCE_FOLDER, exist_ok=True)
        csv_filename = f"attendance_data/{date}.csv"
        
        # Check if file exists and if student already marked
        already_marked = False
        if os.path.exists(csv_filename):
            with open(csv_filename, 'r') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) >= 3 and row[2] == roll:  # Check roll number
                        already_marked = True
                        break
        
        if not already_marked:
            with open(csv_filename, 'a', newline='') as f:
                writer = csv.writer(f)
                # Check if file is empty to add header
                if os.path.getsize(csv_filename) == 0:
                    writer.writerow(['date', 'name', 'roll', 'status', 'time'])
                writer.writerow([date, name, roll, status, time])
        
        return jsonify({'success': True, 'message': f'Attendance marked for {name}'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error marking attendance: {str(e)}'})

# --------- Main ---------

if __name__ == '__main__':
    app.run(debug=True)
