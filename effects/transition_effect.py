"""
Transition effects
"""
import numpy as np
import cv2
from core.effect_base import Effect

class TransitionEffect(Effect):
    """Transition effects like fade, wipe, etc."""
    
    def __init__(self, transition_type: str = "fade", intensity: float = 1.0):
        super().__init__("Transition", {
            'type': transition_type,
            'intensity': intensity
        })
    
    def apply(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        transition_type = self.params['type']
        intensity = self.params['intensity']
        
        if transition_type == "fade":
            # Fade to black/white
            alpha = np.clip(intensity * (1.0 - time_offset * 2), 0, 1)
            frame = (frame * alpha).astype(np.uint8)
        
        elif transition_type == "wipe":
            # Horizontal wipe
            wipe_pos = int(frame.shape[1] * intensity * time_offset * 2)
            wipe_pos = min(wipe_pos, frame.shape[1])
            frame[:, :wipe_pos] = 0
        
        elif transition_type == "zoom":
            # Zoom effect
            scale = 1.0 + intensity * time_offset * 0.5
            h, w = frame.shape[:2]
            center_x, center_y = w // 2, h // 2
            M = cv2.getRotationMatrix2D((center_x, center_y), 0, scale)
            frame = cv2.warpAffine(frame, M, (w, h))
        
        return frame
