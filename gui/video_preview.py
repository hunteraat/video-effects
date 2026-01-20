"""
Video preview widget
"""
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QImage, QPixmap
import cv2
import numpy as np

class VideoPreviewWidget(QWidget):
    """Widget for displaying video preview"""
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(640, 360)
        self.setStyleSheet("background-color: black;")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setText("No video loaded")
        self.label.setStyleSheet("color: white; font-size: 18px;")
        layout.addWidget(self.label)
        
        self.current_pixmap = None
    
    def resizeEvent(self, event):
        """Handle resize event"""
        super().resizeEvent(event)
        # Update current frame if we have one
        if self.current_pixmap is not None:
            self.set_frame_from_pixmap(self.current_pixmap)
    
    def set_frame(self, frame: np.ndarray):
        """Set and display a frame"""
        if frame is None:
            return
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        
        # Create QImage
        q_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        # Scale to fit widget while maintaining aspect ratio
        pixmap = QPixmap.fromImage(q_image)
        self.set_frame_from_pixmap(pixmap)
    
    def set_frame_from_pixmap(self, pixmap: QPixmap):
        """Set frame from pixmap, scaling to fit"""
        self.current_pixmap = pixmap
        
        # Scale to fit widget
        scaled_pixmap = pixmap.scaled(
            self.width(), self.height(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        self.label.setPixmap(scaled_pixmap)
