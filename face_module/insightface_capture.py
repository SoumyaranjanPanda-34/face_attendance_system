import cv2
import insightface

# Initialize model once
app = insightface.app.FaceAnalysis()
app.prepare(ctx_id=0)  # use -1 for CPU if GPU not available


def capture_face_embedding():
    cap = cv2.VideoCapture(0)

    print("Press 's' to capture face")

    while True:
        ret, frame = cap.read()

        if not ret:
            break

        cv2.imshow("Camera", frame)

        key = cv2.waitKey(1)

        if key == ord('s'):
            faces = app.get(frame)

            if len(faces) == 0:
                print("No face detected")
                continue

            # Take first face
            embedding = faces[0].embedding

            cap.release()
            cv2.destroyAllWindows()

            return embedding

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return None