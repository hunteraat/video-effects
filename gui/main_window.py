"""
Main application window
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QPushButton, QFileDialog, QLabel, QSlider, QSpinBox,
                             QDoubleSpinBox, QCheckBox, QComboBox, QGroupBox,
                             QMessageBox, QSplitter, QListWidget, QListWidgetItem)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QImage, QPixmap
import cv2
import numpy as np
from pathlib import Path

from core.video_processor import VideoProcessor
from core.audio_manager import AudioManager
from gui.video_preview import VideoPreviewWidget
from gui.timeline import TimelineWidget
from effects import GlitchEffect, ColorGradingEffect, TransitionEffect, StrobeEffect

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Video Effects - Music Video Editor")
        self.setGeometry(100, 100, 1600, 900)
        
        # Core components
        self.video_processor = VideoProcessor()
        self.audio_manager = AudioManager()
        self.effects_list = []
        self.available_effects = {
            "Glitch": GlitchEffect,
            "Color Grading": ColorGradingEffect,
            "Transition": TransitionEffect,
            "Strobe": StrobeEffect,
        }
        
        # Setup UI
        self.setup_ui()
        
        # Playback timer
        self.playback_timer = QTimer()
        self.playback_timer.timeout.connect(self.update_playback)
        self.playback_timer.setInterval(33)  # ~30 FPS
        
        # Update preview timer
        self.preview_timer = QTimer()
        self.preview_timer.timeout.connect(self.update_preview)
        self.preview_timer.setInterval(33)
        self.preview_timer.start()
    
    def setup_ui(self):
        """Setup the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        # Top toolbar
        toolbar = self.create_toolbar()
        main_layout.addWidget(toolbar)
        
        # Splitter for main content
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - Controls
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Center - Video preview
        self.video_preview = VideoPreviewWidget()
        splitter.addWidget(self.video_preview)
        
        # Right panel - Effects
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 1)
        
        main_layout.addWidget(splitter)
        
        # Timeline
        self.timeline = TimelineWidget()
        self.timeline.time_changed.connect(self.on_timeline_seek)
        self.timeline.effect_added.connect(self.on_add_effect_at_time)
        main_layout.addWidget(self.timeline)
        
        # Status bar
        self.statusBar().showMessage("Ready")
    
    def create_toolbar(self):
        """Create top toolbar"""
        toolbar = QWidget()
        layout = QHBoxLayout(toolbar)
        
        # File buttons
        load_video_btn = QPushButton("Load Video/Image")
        load_video_btn.clicked.connect(self.load_video)
        layout.addWidget(load_video_btn)
        
        load_audio_btn = QPushButton("Load Audio")
        load_audio_btn.clicked.connect(self.load_audio)
        layout.addWidget(load_audio_btn)
        
        layout.addStretch()
        
        # Playback controls
        self.play_btn = QPushButton("▶ Play")
        self.play_btn.clicked.connect(self.toggle_playback)
        layout.addWidget(self.play_btn)
        
        stop_btn = QPushButton("⏹ Stop")
        stop_btn.clicked.connect(self.stop_playback)
        layout.addWidget(stop_btn)
        
        export_btn = QPushButton("Export Video")
        export_btn.clicked.connect(self.export_video)
        layout.addWidget(export_btn)
        
        return toolbar
    
    def create_left_panel(self):
        """Create left control panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Audio controls
        audio_group = QGroupBox("Audio Controls")
        audio_layout = QVBoxLayout(audio_group)
        
        # BPM controls
        bpm_layout = QHBoxLayout()
        bpm_layout.addWidget(QLabel("BPM:"))
        self.bpm_spinbox = QDoubleSpinBox()
        self.bpm_spinbox.setRange(60, 200)
        self.bpm_spinbox.setValue(120)
        self.bpm_spinbox.valueChanged.connect(self.on_bpm_changed)
        bpm_layout.addWidget(self.bpm_spinbox)
        audio_layout.addLayout(bpm_layout)
        
        # Audio offset
        offset_layout = QHBoxLayout()
        offset_layout.addWidget(QLabel("Audio Offset (s):"))
        self.audio_offset_spinbox = QDoubleSpinBox()
        self.audio_offset_spinbox.setRange(-60, 60)
        self.audio_offset_spinbox.setValue(0.0)
        self.audio_offset_spinbox.setSingleStep(0.1)
        self.audio_offset_spinbox.valueChanged.connect(self.on_audio_offset_changed)
        offset_layout.addWidget(self.audio_offset_spinbox)
        audio_layout.addLayout(offset_layout)
        
        # Use video audio
        self.use_video_audio_check = QCheckBox("Use Video Audio")
        self.use_video_audio_check.toggled.connect(self.on_use_video_audio_changed)
        audio_layout.addWidget(self.use_video_audio_check)
        
        # Mix ratio
        mix_layout = QHBoxLayout()
        mix_layout.addWidget(QLabel("Audio Mix:"))
        self.mix_slider = QSlider(Qt.Orientation.Horizontal)
        self.mix_slider.setRange(0, 100)
        self.mix_slider.setValue(50)
        self.mix_slider.valueChanged.connect(self.on_mix_ratio_changed)
        mix_layout.addWidget(self.mix_slider)
        self.mix_label = QLabel("50%")
        mix_layout.addWidget(self.mix_label)
        audio_layout.addLayout(mix_layout)
        
        layout.addWidget(audio_group)
        
        # Timeline snapping
        snap_group = QGroupBox("Timeline")
        snap_layout = QVBoxLayout(snap_group)
        
        self.snap_to_beat_check = QCheckBox("Snap to Beat")
        self.snap_to_beat_check.setChecked(True)
        snap_layout.addWidget(self.snap_to_beat_check)
        
        layout.addWidget(snap_group)
        
        layout.addStretch()
        
        return panel
    
    def create_right_panel(self):
        """Create right effects panel"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Effect selection
        effect_group = QGroupBox("Add Effect")
        effect_layout = QVBoxLayout(effect_group)
        
        self.effect_combo = QComboBox()
        self.effect_combo.addItems(list(self.available_effects.keys()))
        effect_layout.addWidget(self.effect_combo)
        
        add_effect_btn = QPushButton("Add Effect to Timeline")
        add_effect_btn.clicked.connect(self.on_add_effect_clicked)
        effect_layout.addWidget(add_effect_btn)
        
        layout.addWidget(effect_group)
        
        # Active effects list
        effects_list_group = QGroupBox("Active Effects")
        effects_list_layout = QVBoxLayout(effects_list_group)
        
        self.effects_list_widget = QListWidget()
        self.effects_list_widget.itemDoubleClicked.connect(self.on_effect_selected)
        effects_list_layout.addWidget(self.effects_list_widget)
        
        remove_effect_btn = QPushButton("Remove Selected")
        remove_effect_btn.clicked.connect(self.on_remove_effect)
        effects_list_layout.addWidget(remove_effect_btn)
        
        layout.addWidget(effects_list_group)
        
        layout.addStretch()
        
        return panel
    
    def load_video(self):
        """Load video or image file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Video/Image", "",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;Image Files (*.jpg *.jpeg *.png *.bmp);;All Files (*)"
        )
        
        if file_path:
            if Path(file_path).suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp']:
                success = self.video_processor.load_image(file_path)
            else:
                success = self.video_processor.load_video(file_path)
                # Try to load video audio
                if success:
                    self.audio_manager.load_video_audio(file_path)
            
            if success:
                self.statusBar().showMessage(f"Loaded: {Path(file_path).name}")
                self.timeline.set_duration(self.video_processor.get_duration())
                self.update_preview()
            else:
                QMessageBox.warning(self, "Error", "Failed to load video/image")
    
    def load_audio(self):
        """Load audio file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Audio", "",
            "Audio Files (*.mp3 *.wav *.flac *.m4a);;All Files (*)"
        )
        
        if file_path:
            success, error = self.audio_manager.load_audio(file_path)
            if success:
                bpm = self.audio_manager.get_bpm()
                if bpm:
                    self.bpm_spinbox.setValue(bpm)
                self.statusBar().showMessage(f"Loaded audio: {Path(file_path).name} (BPM: {bpm:.1f})")
            else:
                QMessageBox.warning(self, "Error", f"Failed to load audio: {error}")
    
    def toggle_playback(self):
        """Toggle playback"""
        if self.video_processor.is_playing:
            self.video_processor.pause()
            self.playback_timer.stop()
            self.play_btn.setText("▶ Play")
        else:
            self.video_processor.play()
            self.playback_timer.start()
            self.play_btn.setText("⏸ Pause")
    
    def stop_playback(self):
        """Stop playback"""
        self.video_processor.stop()
        self.playback_timer.stop()
        self.play_btn.setText("▶ Play")
        self.timeline.set_time(0.0)
    
    def update_playback(self):
        """Update playback position"""
        self.video_processor.update_playback()
        current_time = self.video_processor.get_current_time()
        self.timeline.set_time(current_time)
    
    def update_preview(self):
        """Update video preview"""
        frame = self.video_processor.get_frame()
        if frame is not None:
            self.video_preview.set_frame(frame)
    
    def on_timeline_seek(self, time: float):
        """Handle timeline seek"""
        self.video_processor.seek_to_time(time)
        self.update_preview()
    
    def on_bpm_changed(self, value: float):
        """Handle BPM change"""
        self.audio_manager.set_bpm(value)
        self.timeline.set_bpm(value)
    
    def on_audio_offset_changed(self, value: float):
        """Handle audio offset change"""
        self.audio_manager.set_audio_offset(value)
    
    def on_use_video_audio_changed(self, checked: bool):
        """Handle use video audio toggle"""
        self.audio_manager.set_use_video_audio(checked)
    
    def on_mix_ratio_changed(self, value: int):
        """Handle mix ratio change"""
        ratio = value / 100.0
        self.audio_manager.set_mix_ratio(ratio)
        self.mix_label.setText(f"{value}%")
    
    def on_add_effect_clicked(self):
        """Add effect at current timeline position"""
        current_time = self.video_processor.get_current_time()
        self.on_add_effect_at_time(current_time)
    
    def on_add_effect_at_time(self, start_time: float):
        """Add effect at specific time"""
        effect_name = self.effect_combo.currentText()
        effect_class = self.available_effects[effect_name]
        effect = effect_class()
        
        # Get duration from timeline or use default
        duration = 1.0  # Default 1 second
        end_time = start_time + duration
        
        # Add to video processor
        self.video_processor.add_effect(effect, start_time, end_time)
        
        # Add to effects list
        effect_item = {
            'effect': effect,
            'start_time': start_time,
            'end_time': end_time,
            'name': effect_name
        }
        self.effects_list.append(effect_item)
        
        # Update UI
        list_item = QListWidgetItem(f"{effect_name} ({start_time:.2f}s - {end_time:.2f}s)")
        self.effects_list_widget.addItem(list_item)
        
        # Update timeline
        self.timeline.add_effect_marker(start_time, end_time, effect_name)
    
    def on_effect_selected(self, item: QListWidgetItem):
        """Handle effect selection (for editing)"""
        index = self.effects_list_widget.row(item)
        if 0 <= index < len(self.effects_list):
            effect_item = self.effects_list[index]
            # Could open effect parameter dialog here
            self.timeline.set_time(effect_item['start_time'])
    
    def on_remove_effect(self):
        """Remove selected effect"""
        current_item = self.effects_list_widget.currentItem()
        if current_item:
            index = self.effects_list_widget.row(current_item)
            if 0 <= index < len(self.effects_list):
                effect_item = self.effects_list.pop(index)
                self.video_processor.remove_effect(index)
                self.effects_list_widget.takeItem(index)
                self.timeline.remove_effect_marker(index)
    
    def export_video(self):
        """Export video with effects"""
        if not self.video_processor.video_path:
            QMessageBox.warning(self, "Error", "No video loaded")
            return
        
        output_path, _ = QFileDialog.getSaveFileName(
            self, "Export Video", "",
            "Video Files (*.mp4);;All Files (*)"
        )
        
        if output_path:
            self.statusBar().showMessage("Exporting video... (This may take a while)")
            # Note: Full export implementation would require processing all frames
            # This is a placeholder - you'd need to implement frame-by-frame export
            QMessageBox.information(self, "Export", "Export functionality requires full implementation of frame processing pipeline")
