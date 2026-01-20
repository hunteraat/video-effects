"""
Audio management with BPM detection and synchronization
"""
import librosa
import soundfile as sf
import numpy as np
from typing import Optional, Tuple
from pathlib import Path
from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip

class AudioManager:
    """Handles audio loading, BPM detection, and synchronization"""
    
    def __init__(self):
        self.audio_path: Optional[str] = None
        self.video_audio_path: Optional[str] = None
        self.detected_bpm: Optional[float] = None
        self.manual_bpm: Optional[float] = None
        self.audio_offset: float = 0.0  # Offset in seconds
        self.use_video_audio: bool = False
        self.mix_ratio: float = 0.5  # 0.0 = only video audio, 1.0 = only uploaded audio
        self.audio_duration: float = 0.0
        self.y: Optional[np.ndarray] = None  # Audio data
        self.sr: int = 22050  # Sample rate
        
    def load_audio(self, audio_path: str) -> Tuple[bool, Optional[str]]:
        """Load audio file and detect BPM"""
        try:
            # Load audio
            self.y, self.sr = librosa.load(audio_path, sr=None)
            self.audio_path = audio_path
            self.audio_duration = librosa.get_duration(y=self.y, sr=self.sr)
            
            # Detect BPM
            tempo, beats = librosa.beat.beat_track(y=self.y, sr=self.sr)
            self.detected_bpm = float(tempo)
            self.manual_bpm = self.detected_bpm
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    def load_video_audio(self, video_path: str) -> Tuple[bool, Optional[str]]:
        """Extract audio from video file"""
        try:
            clip = VideoFileClip(video_path)
            if clip.audio is not None:
                self.video_audio_path = video_path
                # Extract audio to numpy array
                audio_array = clip.audio.to_soundarray(fps=self.sr)
                if len(audio_array.shape) > 1:
                    # Convert stereo to mono
                    self.y = np.mean(audio_array, axis=1)
                else:
                    self.y = audio_array
                self.audio_duration = clip.duration
                clip.close()
                return True, None
            else:
                return False, "Video has no audio track"
        except Exception as e:
            return False, str(e)
    
    def set_bpm(self, bpm: float):
        """Manually set BPM"""
        self.manual_bpm = bpm
    
    def get_bpm(self) -> Optional[float]:
        """Get current BPM (manual if set, otherwise detected)"""
        return self.manual_bpm if self.manual_bpm is not None else self.detected_bpm
    
    def set_audio_offset(self, offset: float):
        """Set audio offset in seconds"""
        self.audio_offset = offset
    
    def get_beat_times(self, start_time: float = 0.0, end_time: Optional[float] = None) -> np.ndarray:
        """Get beat times based on BPM"""
        if self.manual_bpm is None:
            return np.array([])
        
        if end_time is None:
            end_time = self.audio_duration
        
        # Calculate beat interval
        beat_interval = 60.0 / self.manual_bpm
        
        # Generate beat times
        beat_times = []
        current_time = start_time
        while current_time <= end_time:
            beat_times.append(current_time)
            current_time += beat_interval
        
        return np.array(beat_times)
    
    def snap_to_beat(self, time: float, tolerance: float = 0.1) -> float:
        """Snap a time value to the nearest beat"""
        if self.manual_bpm is None:
            return time
        
        beat_interval = 60.0 / self.manual_bpm
        beat_number = round(time / beat_interval)
        snapped_time = beat_number * beat_interval
        
        # Only snap if within tolerance
        if abs(time - snapped_time) <= tolerance:
            return snapped_time
        return time
    
    def get_audio_data(self) -> Tuple[Optional[np.ndarray], int]:
        """Get current audio data and sample rate"""
        return self.y, self.sr
    
    def set_use_video_audio(self, use_video: bool):
        """Set whether to use video audio"""
        self.use_video_audio = use_video
    
    def set_mix_ratio(self, ratio: float):
        """Set mix ratio between video audio and uploaded audio (0.0-1.0)"""
        self.mix_ratio = max(0.0, min(1.0, ratio))
    
    def export_audio(self, video_path: str, output_path: str) -> Tuple[bool, Optional[str]]:
        """Export video with mixed audio"""
        try:
            video = VideoFileClip(video_path)
            
            audio_clips = []
            
            # Add video audio if enabled
            if self.use_video_audio and video.audio is not None:
                video_audio = video.audio
                if self.mix_ratio < 1.0:
                    video_audio = video_audio.volumex(1.0 - self.mix_ratio)
                audio_clips.append(video_audio)
            
            # Add uploaded audio if enabled
            if self.audio_path and self.mix_ratio > 0.0:
                uploaded_audio = AudioFileClip(self.audio_path)
                if self.audio_offset != 0.0:
                    uploaded_audio = uploaded_audio.set_start(self.audio_offset)
                if self.mix_ratio < 1.0:
                    uploaded_audio = uploaded_audio.volumex(self.mix_ratio)
                audio_clips.append(uploaded_audio)
            
            # Composite audio
            if audio_clips:
                final_audio = CompositeAudioClip(audio_clips)
                final_video = video.set_audio(final_audio)
            else:
                final_video = video
            
            final_video.write_videofile(output_path, codec='libx264', audio_codec='aac')
            
            video.close()
            if audio_clips:
                final_audio.close()
                final_video.close()
            
            return True, None
        except Exception as e:
            return False, str(e)
