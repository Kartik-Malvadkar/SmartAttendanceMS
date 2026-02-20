from flask import Flask, jsonify, request
from db_config import get_connection
from flask_cors import CORS   # ✅ ADD THIS
from flask import send_file
import openpyxl
from io import BytesIO
from flask import request
import face_recognition
import numpy as np
import cv2
import base64

app = Flask(__name__)

CORS(app, origins=["http://localhost:5173"])  # ✅ ADD THIS

@app.route("/api/students")
def get_students():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()
    return jsonify(students)

@app.route("/api/attendance")
def get_attendance():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    selected_date = request.args.get("date")

    query = """
        SELECT a.id, s.name, s.roll_no, s.class, a.date, a.time, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.id
    """

    if selected_date:
        query += " WHERE a.date = %s"
        cursor.execute(query, (selected_date,))
    else:
        cursor.execute(query)

    attendance = cursor.fetchall()

    for record in attendance:
        record["date"] = str(record["date"])
        record["time"] = str(record["time"])

    conn.close()
    return jsonify(attendance)


@app.route("/api/dashboard-stats")
def dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor()

    # Total students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total attendance entries
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "total_students": total_students,
        "today_present": total_attendance
    })

@app.route("/api/attendance-percentage")
def attendance_percentage():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            s.id,
            s.name,
            s.roll_no,
            COUNT(a.id) as total_present
        FROM students s
        LEFT JOIN attendance a ON s.id = a.student_id
        GROUP BY s.id
    """)

    results = cursor.fetchall()

    # For demo: assuming total classes = 10
    TOTAL_CLASSES = 10

    for r in results:
        percentage = (r["total_present"] / TOTAL_CLASSES) * 100
        r["percentage"] = round(percentage, 2)

    conn.close()
    return jsonify(results)

@app.route("/api/export-attendance")
def export_attendance():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT s.name, s.roll_no, s.class, a.date, a.time, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.id
    """)

    data = cursor.fetchall()
    conn.close()

    # Create Excel workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Attendance Report"

    # Headers
    headers = ["Name", "Roll No", "Class", "Date", "Time", "Status"]
    ws.append(headers)

    for row in data:
        ws.append([
            row["name"],
            row["roll_no"],
            row["class"],
            str(row["date"]),
            str(row["time"]),
            row["status"]
        ])

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    return send_file(
        file_stream,
        download_name="attendance_report.xlsx",
        as_attachment=True
    )

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    # Hardcoded for demo
    if username == "admin" and password == "1234":
        return jsonify({"success": True})
    else:
        return jsonify({"success": False}), 401
    
@app.route("/api/camera-status")
def camera_status():
    return jsonify({"status": "Active"})

@app.route("/api/register-student", methods=["POST"])
def register_student():
    data = request.json

    name = data["name"]
    roll_no = data["roll_no"]
    class_name = data["class"]
    image_data = data["image"]

    # Decode base64 image
    img_bytes = base64.b64decode(image_data.split(",")[1])
    nparr = np.frombuffer(img_bytes, np.uint8)
    frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    rgb_frame = frame[:, :, ::-1]
    face_locations = face_recognition.face_locations(rgb_frame)

    if len(face_locations) != 1:
        return jsonify({"error": "One face required"}), 400

    encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO students (name, roll_no, class, face_encoding) VALUES (%s, %s, %s, %s)",
        (name, roll_no, class_name, encoding.tobytes())
    )

    conn.commit()
    conn.close()

    return jsonify({"success": True})



if __name__ == "__main__":
    app.run(debug=True)