# import cv2, os
# import numpy as np

# def train_faces():
#     recognizer = cv2.face.LBPHFaceRecognizer_create()

#     faces = []
#     ids = []

#     for file in os.listdir("static/faces"):
#         path = "static/faces/" + file
#         img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
#         id = int(file.split(".")[0])
#         faces.append(img)
#         ids.append(id)

#     if len(faces) > 0:
#         recognizer.train(faces, np.array(ids))
#         os.makedirs("recognizer", exist_ok=True)
#         recognizer.save("recognizer/trainer.yml")


import cv2
import os
import numpy as np

def train_faces():

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    faces = []
    ids = []

    path = "static/faces"

    for file in os.listdir(path):

        if "_" not in file:
            continue

        img = cv2.imread(os.path.join(path,file), cv2.IMREAD_GRAYSCALE)

        face_id = int(file.split("_")[0])

        faces.append(img)
        ids.append(face_id)

    if len(faces) == 0:
        return

    os.makedirs("recognizer", exist_ok=True)

    recognizer.train(faces, np.array(ids))
    recognizer.save("recognizer/trainer.yml")
