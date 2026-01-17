import cv2
import numpy as np

class MaskDetector:
    def __init__(self):
        # Threshold: Lower score means the bottom half is VERY different from top half
        self.MASK_THRESHOLD = 0.6  
    
    def detect_mask(self, face_crop):
        """
        Analyzes a face image to determine if a mask is present.
        Returns: 'Mask' or 'No Mask'
        """
        if face_crop is None or face_crop.size == 0:
            return "Unknown"
            
        try:
            # 1. Convert to HSV (Hue Saturation Value) for better color analysis
            hsv = cv2.cvtColor(face_crop, cv2.COLOR_BGR2HSV)
            
            # 2. Split face into Top (Forehead) and Bottom (Nose/Mouth)
            h, w, _ = hsv.shape
            top_half = hsv[0:int(h/2), 0:w]
            bottom_half = hsv[int(h/2):h, 0:w]
            
            # 3. Calculate Histograms (Color distribution)
            # We look at Hue (Color) and Saturation (Vibrancy)
            hist_top = cv2.calcHist([top_half], [0, 1], None, [180, 256], [0, 180, 0, 256])
            hist_bottom = cv2.calcHist([bottom_half], [0, 1], None, [180, 256], [0, 180, 0, 256])
            
            # 4. Normalize histograms to compare them
            cv2.normalize(hist_top, hist_top, 0, 1, cv2.NORM_MINMAX)
            cv2.normalize(hist_bottom, hist_bottom, 0, 1, cv2.NORM_MINMAX)
            
            # 5. Compare Similarity (Correlation)
            similarity = cv2.compareHist(hist_top, hist_bottom, cv2.HISTCMP_CORREL)
            
            # Debugging: Print score to console if needed
            # print(f"Mask Similarity Score: {similarity:.4f}")

            # 6. Decision Logic
            # If similarity is HIGH, top and bottom are same color (Skin) -> NO MASK
            # If similarity is LOW, top and bottom are different (Mask) -> MASK
            
            if similarity < self.MASK_THRESHOLD:
                return "Mask Detected"
            else:
                return "No Mask"

        except Exception as e:
            print(f"Mask Check Error: {e}")
            return "Unknown"