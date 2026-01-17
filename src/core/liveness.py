import cv2
import mediapipe as mp
import numpy as np

class LivenessDetector:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        # Refine landmarks=True gives us detailed iris/eye points
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # MediaPipe landmark indices for Left and Right eyes
        self.LEFT_EYE = [362, 385, 387, 263, 373, 380]
        self.RIGHT_EYE = [33, 160, 158, 133, 153, 144]
        
        # EAR Threshold: Below 0.20 usually means eyes are closed
        self.BLINK_THRESHOLD = 0.21 

    def calculate_ear(self, landmarks, indices):
        """Calculate Eye Aspect Ratio (EAR) to detect blinking."""
        # Convert landmarks to numpy arrays for easy math
        # Indices: 0=LeftCorner, 3=RightCorner, 1,2=Top, 4,5=Bottom
        p1 = np.array(landmarks[indices[0]])
        p4 = np.array(landmarks[indices[3]])
        
        p2 = np.array(landmarks[indices[1]])
        p6 = np.array(landmarks[indices[5]])
        
        p3 = np.array(landmarks[indices[2]])
        p5 = np.array(landmarks[indices[4]])

        # Vertical distances
        v1 = np.linalg.norm(p2 - p6)
        v2 = np.linalg.norm(p3 - p5)
        
        # Horizontal distance
        h = np.linalg.norm(p1 - p4)

        # EAR Formula
        ear = (v1 + v2) / (2.0 * h)
        return ear

    def check_liveness(self, frame):
        """
        Input: BGR Frame
        Output: (is_blinking_bool, face_detected_bool)
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                h, w, _ = frame.shape
                landmarks = []
                
                # Convert normalized landmarks to (x,y) pixels
                for lm in face_landmarks.landmark:
                    landmarks.append((int(lm.x * w), int(lm.y * h)))

                # Calculate EAR for both eyes
                left_ear = self.calculate_ear(landmarks, self.LEFT_EYE)
                right_ear = self.calculate_ear(landmarks, self.RIGHT_EYE)

                # Average EAR across both eyes
                avg_ear = (left_ear + right_ear) / 2.0

                # Return True if EAR is below threshold (Blink detected)
                if avg_ear < self.BLINK_THRESHOLD:
                    return True, True 
                else:
                    return False, True # Face found, but eyes open
        
        return False, False # No face found