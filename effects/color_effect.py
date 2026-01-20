"""
Color grading effects
"""
import numpy as np
import cv2
from core.effect_base import Effect

class ColorGradingEffect(Effect):
    """Color grading effect with brightness, contrast, saturation, and hue adjustments"""
    
    def __init__(self, brightness: float = 0.0, contrast: float = 1.0, 
                 saturation: float = 1.0, hue_shift: float = 0.0):
        super().__init__("Color Grading", {
            'brightness': brightness,
            'contrast': contrast,
            'saturation': saturation,
            'hue_shift': hue_shift
        })
    
    def apply(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        brightness = self.params['brightness']
        contrast = self.params['contrast']
        saturation = self.params['saturation']
        hue_shift = self.params['hue_shift']
        
        # Convert to float for processing
        frame_float = frame.astype(np.float32)
        
        # Apply brightness
        frame_float += brightness * 255
        
        # Apply contrast
        frame_float = (frame_float - 127.5) * contrast + 127.5
        
        # Clip values
        frame_float = np.clip(frame_float, 0, 255)
        
        # Convert to HSV for saturation and hue
        hsv = cv2.cvtColor(frame_float.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        
        # Apply saturation
        hsv[:, :, 1] *= saturation
        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        
        # Apply hue shift
        hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180
        
        # Convert back to BGR
        frame = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
        
        return frame
