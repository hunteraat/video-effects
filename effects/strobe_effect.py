"""
Strobe/flash effect
"""
import numpy as np
from core.effect_base import Effect

class StrobeEffect(Effect):
    """Strobe/flash effect that flashes at regular intervals"""
    
    def __init__(self, frequency: float = 2.0, intensity: float = 1.0):
        super().__init__("Strobe", {
            'frequency': frequency,  # Flashes per second
            'intensity': intensity   # Flash intensity (0-1)
        })
    
    def apply(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        frequency = self.params['frequency']
        intensity = self.params['intensity']
        
        # Calculate if we're in a flash period
        period = 1.0 / frequency
        phase = (time_offset % period) / period
        
        # Flash for 10% of the period
        if phase < 0.1:
            # Apply white flash
            flash_amount = intensity * (1.0 - phase * 10)
            frame = frame.astype(np.float32)
            frame = frame * (1.0 - flash_amount) + 255 * flash_amount
            frame = np.clip(frame, 0, 255).astype(np.uint8)
        
        return frame
