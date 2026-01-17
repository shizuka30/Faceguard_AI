import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis

class FaceEngine:
    def __init__(self):
        """
        Initializes the InsightFace AI Model.
        Uses 'buffalo_l' model pack (ArcFace + RetinaFace).
        """
        print(" [Core] Initializing FaceGuard AI Engine...")
        
        # Initialize the app with CPU provider for compatibility
        self.app = FaceAnalysis(name='buffalo_l', providers=['CPUExecutionProvider'])
        
        # Prepare the model (ctx_id=0 for GPU, but ignored by CPUProvider)
        # det_size=(640, 640) is standard detection resolution
        self.app.prepare(ctx_id=0, det_size=(640, 640))
        
        print(" [Core] AI Engine Loaded Successfully.")

    def analyze_frame(self, frame):
        """
        Detects all faces in a video frame.
        Returns a list of face objects (containing bbox, landmarks, embedding).
        """
        return self.app.get(frame)

    def get_embedding(self, face_obj):
        """
        Extracts the 512-dimension vector from a specific face object.
        """
        return face_obj.embedding