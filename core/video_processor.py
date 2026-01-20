"""
Video processing engine for uploaded video files
Handles video loading, processing, and preview of uploaded media
"""
import cv2
import numpy as np
from typing import Optional, Callable, Tuple
from pathlib import Path
import threading
import time

class VideoProcessor:
    """Handles video loading, processing, and preview of uploaded video files"""
    
    def __init__(self, preview_width: int = 1280, preview_height: int = 720):
        self.preview_width = preview_width
        self.preview_height = preview_height
        self.cap: Optional[cv2.VideoCapture] = None
        self.video_path: Optional[str] = None
        self.fps: float = 30.0
        self.frame_count: int = 0
        self.current_frame: int = 0
        self.is_playing: bool = False
        self.playback_speed: float = 1.0
        self.current_frame_data: Optional[np.ndarray] = None
        self.effects: list = []
        self.lock = threading.Lock()
        
    def load_video(self, video_path: str) -> bool:
        """Load a video file"""
        try:
            self.cap = cv2.VideoCapture(video_path)
            if not self.cap.isOpened():
                return False
            
            self.video_path = video_path
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.current_frame = 0
            
            # Seek to first frame
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
            if ret:
                self.current_frame_data = self._resize_for_preview(frame)
            
            return True
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def load_image(self, image_path: str) -> bool:
        """Load an image file (treats as single frame video)"""
        try:
            frame = cv2.imread(image_path)
            if frame is None:
                return False
            
            self.video_path = image_path
            self.fps = 30.0  # Default FPS for images
            self.frame_count = 1
            self.current_frame = 0
            self.current_frame_data = self._resize_for_preview(frame)
            self.cap = None  # No video capture needed for images
            
            return True
        except Exception as e:
            print(f"Error loading image: {e}")
            return False
    
    def _resize_for_preview(self, frame: np.ndarray) -> np.ndarray:
        """Resize frame for preview while maintaining aspect ratio"""
        h, w = frame.shape[:2]
        aspect = w / h
        
        if w > h:
            new_w = min(self.preview_width, w)
            new_h = int(new_w / aspect)
        else:
            new_h = min(self.preview_height, h)
            new_w = int(new_h * aspect)
        
        return cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
    
    def get_frame(self, frame_number: Optional[int] = None) -> Optional[np.ndarray]:
        """Get a specific frame or current frame"""
        if self.current_frame_data is None:
            return None
        
        if frame_number is not None and frame_number != self.current_frame:
            self.seek_to_frame(frame_number)
        
        frame = self.current_frame_data.copy()
        
        # Apply effects
        with self.lock:
            for effect_func, start_time, end_time in self.effects:
                current_time = self.current_frame / self.fps if self.fps > 0 else 0
                if start_time <= current_time <= end_time:
                    frame = effect_func(frame, current_time - start_time)
        
        return frame
    
    def seek_to_frame(self, frame_number: int):
        """Seek to a specific frame"""
        if self.cap is None:
            return
        
        frame_number = max(0, min(frame_number, self.frame_count - 1))
        self.current_frame = frame_number
        
        if self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = self.cap.read()
            if ret:
                self.current_frame_data = self._resize_for_preview(frame)
    
    def seek_to_time(self, time_seconds: float):
        """Seek to a specific time in seconds"""
        frame_number = int(time_seconds * self.fps)
        self.seek_to_frame(frame_number)
    
    def play(self):
        """Start playback"""
        self.is_playing = True
    
    def pause(self):
        """Pause playback"""
        self.is_playing = False
    
    def stop(self):
        """Stop playback and reset to beginning"""
        self.is_playing = False
        self.seek_to_frame(0)
    
    def add_effect(self, effect_func: Callable, start_time: float, end_time: float):
        """Add an effect to be applied during playback"""
        with self.lock:
            self.effects.append((effect_func, start_time, end_time))
    
    def clear_effects(self):
        """Clear all effects"""
        with self.lock:
            self.effects.clear()
    
    def remove_effect(self, index: int):
        """Remove a specific effect"""
        with self.lock:
            if 0 <= index < len(self.effects):
                self.effects.pop(index)
    
    def get_duration(self) -> float:
        """Get video duration in seconds"""
        return self.frame_count / self.fps if self.fps > 0 else 0
    
    def get_current_time(self) -> float:
        """Get current playback time in seconds"""
        return self.current_frame / self.fps if self.fps > 0 else 0
    
    def update_playback(self):
        """Update playback position (call in main loop)"""
        if not self.is_playing or self.cap is None:
            return
        
        if self.current_frame >= self.frame_count - 1:
            self.pause()
            return
        
        self.current_frame += int(self.playback_speed)
        self.seek_to_frame(self.current_frame)
    
    def release(self):
        """Release resources"""
        if self.cap is not None:
            self.cap.release()
        self.cap = None
        self.current_frame_data = None
