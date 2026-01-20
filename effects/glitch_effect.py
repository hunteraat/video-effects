"""
Glitch effect implementation
"""
import numpy as np
import cv2
from core.effect_base import Effect

class GlitchEffect(Effect):
    """Digital glitch effect with RGB channel shifting"""
    
    def __init__(self, intensity: float = 0.5, speed: float = 1.0):
        super().__init__("Glitch", {
            'intensity': intensity,
            'speed': speed
        })
    
    def apply(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        intensity = self.params['intensity']
        speed = self.params['speed']
        
        # Create glitch effect based on time
        glitch_amount = int(intensity * 20 * (1 + np.sin(time_offset * speed * 10)))
        
        if glitch_amount > 0:
            # Split channels
            b, g, r = cv2.split(frame)
            
            # Shift channels horizontally
            shift = glitch_amount
            b_shifted = np.roll(b, shift, axis=1)
            r_shifted = np.roll(r, -shift, axis=1)
            
            # Merge channels
            frame = cv2.merge([b_shifted, g, r_shifted])
            
            # Add some random noise
            noise = np.random.randint(-10, 10, frame.shape, dtype=np.int16)
            frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        
        return frame
