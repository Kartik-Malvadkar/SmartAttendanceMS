import cv2
import face_recognition
import pickle
import numpy as np
from db_config import get_connection

name = input("Enter Student Name: ")
roll_no = input("Enter Roll Number: ")
class_name = input("Enter Class: ")

video_capture = cv2.VideoCapture(0)

print("Press 's' to capture face")
print("Press 'q' to quit")

while True:
    ret, frame = video_capture.read()

    if not ret or frame is None:
        print("Camera not working...")
        continue

    frame = cv2.resize(frame, (640, 480))
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb_frame = np.ascontiguousarray(rgb_frame, dtype=np.uint8)

    face_locations = face_recognition.face_locations(rgb_frame)

    for (top, right, bottom, left) in face_locations:
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

    cv2.imshow("Register Face", frame)

    key = cv2.waitKey(1) & 0xFF

    # 🔹 Quit system
    if key == ord('q'):
        print("Registration Cancelled.")
        break

    # 🔹 Save face
    if key == ord('s'):
        if len(face_locations) == 1:

            encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]

            # Insert into DB
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO students (name, roll_no, class) VALUES (%s, %s, %s)",
                (name, roll_no, class_name)
            )

            conn.commit()
            conn.close()

            # Save encoding
            data = {"name": name, "encoding": encoding}

            with open(f"encodings/{name}.pkl", "wb") as f:
                pickle.dump(data, f)

            print("Face Registered + Saved to Database Successfully!")
            break
        else:
            print("Make sure only one face is visible.")

video_capture.release()
cv2.destroyAllWindows()