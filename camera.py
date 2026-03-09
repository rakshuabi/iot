

import cv2
import os
import datetime
import sqlite3
import time
import winsound


from train import train_faces


# Load face detector
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


# ============================
# Generate numeric face id
# ============================

def generate_face_id():
    path = "static/faces"
    os.makedirs(path, exist_ok=True)

    existing = []

    for file in os.listdir(path):
        if "_" in file:
            try:
                existing.append(int(file.split("_")[0]))
            except:
                pass

    if existing:
        return max(existing) + 1
    else:
        return 1


# ============================
# Capture face (Register)
# ============================

# def capture_face(regno):
#     os.makedirs("static/faces", exist_ok=True)

#     face_id = generate_face_id()

#     cam = cv2.VideoCapture(0)

#     print("📸 Camera opened for face registration...")

#     while True:
#         ret, frame = cam.read()
#         if not ret:
#             continue

#         gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

#         faces = face_detector.detectMultiScale(gray, 1.3, 5)

#         for (x, y, w, h) in faces:

#             filename = f"static/faces/{face_id}_{regno}.jpg"

#             cv2.imwrite(filename, gray[y:y+h, x:x+w])

#             print("✅ Face captured:", filename)

#             cam.release()
#             cv2.destroyAllWindows()

#             # Train immediately
#             train_faces()

#             return

#         cv2.imshow("Register Face - Press ESC to cancel", frame)

#         if cv2.waitKey(1) == 27:
#             break

#     cam.release()
#     cv2.destroyAllWindows()


import cv2
import os
import datetime
import sqlite3
import time
try:
    import winsound  # Windows sound alert
except:
    pass

from train import train_faces

# Load face detector
face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)


# ============================
# Generate numeric face id
# ============================
def generate_face_id():
    path = "static/faces"
    os.makedirs(path, exist_ok=True)

    existing = []

    for file in os.listdir(path):
        if "_" in file:
            try:
                existing.append(int(file.split("_")[0]))
            except:
                pass

    if existing:
        return max(existing) + 1
    else:
        return 1


# ============================
# Capture multiple face samples
# ============================
def capture_face(regno):
    os.makedirs("static/faces", exist_ok=True)

    face_id = generate_face_id()
    cam = cv2.VideoCapture(0)

    sample_count = 0
    print("📸 Capturing face samples for:", regno)

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_detector.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            sample_count += 1
            filename = f"static/faces/{face_id}_{regno}_{sample_count}.jpg"
            cv2.imwrite(filename, gray[y:y+h, x:x+w])
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

        cv2.putText(frame, f"Sample {sample_count}/10", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        cv2.imshow("Register Face - Press ESC to cancel", frame)

        if cv2.waitKey(100) == 27:
            break
        if sample_count >= 10:
            break

    cam.release()
    cv2.destroyAllWindows()

    train_faces()
    print("✅ Face registration complete and trained!")


# ============================
# Attendance streaming generator
# ============================
def gen_frames():
    # Check trained model exists
    if not os.path.exists("recognizer/trainer.yml"):
        print("❌ No trained model found!")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("recognizer/trainer.yml")

    cam = cv2.VideoCapture(0)
    db = sqlite3.connect("database.db", check_same_thread=False)
    cur = db.cursor()

    start_time = time.time()
    duration = 600  # 10 minutes

    print("🎥 Live attendance started...")

    while True:
        elapsed = time.time() - start_time
        if elapsed > duration:
            print("⏰ Attendance time over. Closing camera...")
            break  # auto close after 10 minutes

        remaining = int(duration - elapsed)
        mins = remaining // 60
        secs = remaining % 60

        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_detector.detectMultiScale(gray, 1.3, 5)

        now = datetime.datetime.now()
        hour_block = now.strftime("%H")  # e.g., 10, 11, 12...

        # Show countdown timer
        cv2.putText(frame, f"Time Left: {mins:02d}:{secs:02d}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        for (x, y, w, h) in faces:
            face_id, confidence = recognizer.predict(gray[y:y+h, x:x+w])

            if confidence < 70:  # good match
                regno = None
                for file in os.listdir("static/faces"):
                    if file.startswith(str(face_id) + "_"):
                        regno = file.split("_")[1]  # get regno
                        break

                if regno:
                    # get student name
                    cur.execute("SELECT name FROM students WHERE regno=?", (regno,))
                    row = cur.fetchone()
                    if row:
                        name = row[0]

                        # check duplicate attendance in same hour
                        cur.execute("""
                            SELECT * FROM attendance
                            WHERE regno=? AND hour=? AND DATE(datetime)=DATE('now')
                        """, (regno, hour_block))

                        if cur.fetchone() is None:
                            dt = now.strftime("%Y-%m-%d %H:%M:%S")
                            cur.execute("""
                                INSERT INTO attendance
                                (regno,name,hour,datetime,confidence,status)
                                VALUES(?,?,?,?,?,?)
                            """, (regno, name, hour_block, dt, round(confidence, 2), "Present"))
                            db.commit()

                            # sound alert
                            try:
                                winsound.Beep(900, 300)
                            except:
                                pass

                        # draw rectangle + name
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, f"{name}", (x, y-10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            else:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (x, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    cam.release()
    db.close()
    print("Camera and DB closed successfully.")
