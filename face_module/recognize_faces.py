import cv2
import insightface
import numpy as np
from datetime import datetime
from extensions import db
from models.models import User, Attendance

# Load model
app = insightface.app.FaceAnalysis()
app.prepare(ctx_id=0)  # -1 for CPU


def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def recognize_and_mark():
    cap = cv2.VideoCapture(0)

    # Load all users with embeddings
    users = User.query.all()

    known_embeddings = []
    user_ids = []

    for user in users:
        if user.face_embedding is not None:
            known_embeddings.append(user.face_embedding)
            user_ids.append(user.id)

    print("Press 'q' to quit")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        faces = app.get(frame)

        for face in faces:
            embedding = face.embedding

            best_match_id = None
            best_score = -1

            for i, known_emb in enumerate(known_embeddings):
                score = cosine_similarity(embedding, known_emb)

                if score > best_score:
                    best_score = score
                    best_match_id = user_ids[i]

            # Threshold check
            if best_score > 0.5:
                user = User.query.get(best_match_id)

                now = datetime.now()
                date = now.strftime("%Y-%m-%d")
                time = now.strftime("%H:%M:%S")

                # Prevent duplicate marking
                existing = Attendance.query.filter_by(user_id=user.id, date=date).first()

                if not existing:
                    new_attendance = Attendance(
                        user_id=user.id,
                        date=date,
                        time=time
                    )
                    db.session.add(new_attendance)
                    db.session.commit()

                    print(f"{user.name} marked present")

                cv2.putText(frame, user.name, (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            else:
                cv2.putText(frame, "Unknown", (50, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow("Attendance System", frame)

        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()