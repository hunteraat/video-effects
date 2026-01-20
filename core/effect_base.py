"""
Base class for video effects
"""
from abc import ABC, abstractmethod
import numpy as np
from typing import Dict, Any

class Effect(ABC):
    """Base class for all video effects"""
    
    def __init__(self, name: str, params: Dict[str, Any] = None):
        self.name = name
        self.params = params or {}
    
    @abstractmethod
    def apply(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        """
        Apply effect to a frame
        
        Args:
            frame: Input frame (BGR format)
            time_offset: Time offset from effect start (in seconds)
        
        Returns:
            Modified frame
        """
        pass
    
    def get_params(self) -> Dict[str, Any]:
        """Get effect parameters"""
        return self.params
    
    def set_param(self, key: str, value: Any):
        """Set an effect parameter"""
        self.params[key] = value
    
    def __call__(self, frame: np.ndarray, time_offset: float) -> np.ndarray:
        """Make effect callable"""
        return self.apply(frame, time_offset)
