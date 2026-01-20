"""
Timeline widget with BPM snapping
"""
from PyQt6.QtWidgets import QWidget, QSlider, QLabel, QHBoxLayout, QVBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QColor, QFont
import math

class TimelineWidget(QWidget):
    """Timeline widget with beat snapping"""
    
    time_changed = pyqtSignal(float)
    effect_added = pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(150)
        self.setMaximumHeight(200)
        
        self.duration = 0.0
        self.current_time = 0.0
        self.bpm = 120.0
        self.snap_to_beat = True
        self.effect_markers = []  # List of (start_time, end_time, name)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup timeline UI"""
        layout = QVBoxLayout(self)
        
        # Time display
        time_layout = QHBoxLayout()
        self.time_label = QLabel("00:00 / 00:00")
        time_layout.addWidget(self.time_label)
        time_layout.addStretch()
        layout.addLayout(time_layout)
        
        # Timeline slider
        self.timeline_slider = QSlider(Qt.Orientation.Horizontal)
        self.timeline_slider.setMinimum(0)
        self.timeline_slider.setMaximum(1000)
        self.timeline_slider.valueChanged.connect(self.on_slider_changed)
        layout.addWidget(self.timeline_slider)
        
        # Timeline canvas (for drawing beats and effects)
        self.timeline_canvas = TimelineCanvas(self)
        self.timeline_canvas.time_clicked.connect(self.on_time_clicked)
        layout.addWidget(self.timeline_canvas)
    
    def set_duration(self, duration: float):
        """Set timeline duration"""
        self.duration = max(0.0, duration)
        self.timeline_slider.setMaximum(int(self.duration * 100))
        self.timeline_canvas.set_duration(self.duration)
        self.update_time_display()
    
    def set_time(self, time: float):
        """Set current time"""
        self.current_time = max(0.0, min(time, self.duration))
        self.timeline_slider.setValue(int(self.current_time * 100))
        self.timeline_canvas.set_current_time(self.current_time)
        self.update_time_display()
    
    def set_bpm(self, bpm: float):
        """Set BPM for beat snapping"""
        self.bpm = bpm
        self.timeline_canvas.set_bpm(bpm)
        self.timeline_canvas.update()
    
    def set_snap_to_beat(self, snap: bool):
        """Enable/disable beat snapping"""
        self.snap_to_beat = snap
        self.timeline_canvas.set_snap_to_beat(snap)
    
    def on_slider_changed(self, value: int):
        """Handle slider change"""
        time = value / 100.0
        if self.snap_to_beat:
            time = self.snap_time_to_beat(time)
        self.current_time = time
        self.timeline_canvas.set_current_time(time)
        self.update_time_display()
        self.time_changed.emit(time)
    
    def on_time_clicked(self, time: float):
        """Handle timeline click"""
        if self.snap_to_beat:
            time = self.snap_time_to_beat(time)
        self.set_time(time)
        self.time_changed.emit(time)
    
    def snap_time_to_beat(self, time: float) -> float:
        """Snap time to nearest beat"""
        if self.bpm <= 0:
            return time
        
        beat_interval = 60.0 / self.bpm
        beat_number = round(time / beat_interval)
        snapped_time = beat_number * beat_interval
        
        # Only snap if within tolerance
        tolerance = beat_interval * 0.2
        if abs(time - snapped_time) <= tolerance:
            return snapped_time
        return time
    
    def add_effect_marker(self, start_time: float, end_time: float, name: str):
        """Add effect marker to timeline"""
        self.effect_markers.append((start_time, end_time, name))
        self.timeline_canvas.set_effect_markers(self.effect_markers)
        self.timeline_canvas.update()
    
    def remove_effect_marker(self, index: int):
        """Remove effect marker"""
        if 0 <= index < len(self.effect_markers):
            self.effect_markers.pop(index)
            self.timeline_canvas.set_effect_markers(self.effect_markers)
            self.timeline_canvas.update()
    
    def update_time_display(self):
        """Update time display label"""
        current_str = self.format_time(self.current_time)
        duration_str = self.format_time(self.duration)
        self.time_label.setText(f"{current_str} / {duration_str}")
    
    def format_time(self, seconds: float) -> str:
        """Format time as MM:SS"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"


class TimelineCanvas(QWidget):
    """Canvas for drawing timeline with beats and effects"""
    
    time_clicked = pyqtSignal(float)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration = 0.0
        self.current_time = 0.0
        self.bpm = 120.0
        self.snap_to_beat = True
        self.effect_markers = []
        self.setMinimumHeight(60)
    
    def set_duration(self, duration: float):
        """Set timeline duration"""
        self.duration = duration
        self.update()
    
    def set_current_time(self, time: float):
        """Set current time"""
        self.current_time = time
        self.update()
    
    def set_bpm(self, bpm: float):
        """Set BPM"""
        self.bpm = bpm
        self.update()
    
    def set_snap_to_beat(self, snap: bool):
        """Set snap to beat"""
        self.snap_to_beat = snap
        self.update()
    
    def set_effect_markers(self, markers: list):
        """Set effect markers"""
        self.effect_markers = markers
        self.update()
    
    def paintEvent(self, event):
        """Paint timeline"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # Draw background
        painter.fillRect(0, 0, width, height, QColor(40, 40, 40))
        
        if self.duration <= 0:
            return
        
        # Draw beat markers
        if self.bpm > 0:
            beat_interval = 60.0 / self.bpm
            num_beats = int(self.duration / beat_interval) + 1
            
            painter.setPen(QPen(QColor(100, 100, 100), 1))
            for i in range(num_beats):
                beat_time = i * beat_interval
                if beat_time <= self.duration:
                    x = int((beat_time / self.duration) * width)
                    painter.drawLine(x, 0, x, height)
                    
                    # Draw beat number every 4 beats
                    if i % 4 == 0:
                        painter.setPen(QPen(QColor(150, 150, 150), 2))
                        painter.drawLine(x, 0, x, height)
                        painter.setPen(QPen(QColor(100, 100, 100), 1))
        
        # Draw effect markers
        for start_time, end_time, name in self.effect_markers:
            start_x = int((start_time / self.duration) * width)
            end_x = int((end_time / self.duration) * width)
            effect_width = max(2, end_x - start_x)
            
            painter.fillRect(start_x, 10, effect_width, height - 20, QColor(100, 150, 255, 180))
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            painter.drawRect(start_x, 10, effect_width, height - 20)
        
        # Draw current time indicator
        if self.duration > 0:
            current_x = int((self.current_time / self.duration) * width)
            painter.setPen(QPen(QColor(255, 0, 0), 2))
            painter.drawLine(current_x, 0, current_x, height)
    
    def mousePressEvent(self, event):
        """Handle mouse click"""
        if self.duration > 0:
            x = event.position().x()
            time = (x / self.width()) * self.duration
            time = max(0.0, min(time, self.duration))
            self.time_clicked.emit(time)
