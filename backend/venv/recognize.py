import cv2
import face_recognition
import pickle
import os
from db_config import get_connection
from datetime import datetime

known_encodings = []
known_names = []

# Load saved encodings
if not os.path.exists("encodings"):
    os.makedirs("encodings")

for file in os.listdir("encodings"):
    with open(f"encodings/{file}", "rb") as f:
        data = pickle.load(f)
        known_encodings.append(data["encoding"])
        known_names.append(data["name"])

video_capture = cv2.VideoCapture(0)

print("Press 'q' to exit")

try:
    while True:
        ret, frame = video_capture.read()
        if not ret:
            print("Camera error...")
            break

        rgb_frame = frame[:, :, ::-1]

        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):

            matches = face_recognition.compare_faces(known_encodings, face_encoding)
            name = "Unknown"

            if True in matches:
                match_index = matches.index(True)
                name = known_names[match_index]
                print("Recognized:", name)

                try:
                    conn = get_connection()
                    cursor = conn.cursor(buffered=True)

                    cursor.execute("SELECT id FROM students WHERE name=%s", (name,))
                    result = cursor.fetchone()

                    if result:
                        student_id = result[0]
                        today = datetime.now().date()
                        current_time = datetime.now().time()

                        cursor.execute(
                            "SELECT * FROM attendance WHERE student_id=%s AND date=%s",
                            (student_id, today)
                        )
                        already_marked = cursor.fetchone()

                        if not already_marked:
                            cursor.execute(
                                "INSERT INTO attendance (student_id, date, time, status) VALUES (%s, %s, %s, %s)",
                                (student_id, today, current_time, "Present")
                            )
                            conn.commit()
                            print("Attendance Marked")

                    conn.close()

                except Exception as e:
                    print("Database Error:", e)

            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    video_capture.release()
    cv2.destroyAllWindows()