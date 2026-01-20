# Quick Start Guide

## First Time Setup

1. **Install Python 3.10+** if you haven't already
   - Check: `python --version`

2. **Install FFmpeg** (required for audio processing)
   
   **Option A: Direct Download (Recommended)**
   - Go to https://www.gyan.dev/ffmpeg/builds/ (Windows builds)
   - Download "ffmpeg-release-essentials.zip" (or latest release)
   - Extract the zip file to a location like `C:\ffmpeg`
   - Inside the extracted folder, you should see a `bin` folder containing `ffmpeg.exe`
   - Add the `bin` folder to your PATH:
     - Open System Properties → Environment Variables
     - Edit "Path" in User variables
     - Add: `C:\ffmpeg\bin` (or wherever you extracted it)
   - Verify: Open PowerShell/CMD and run `ffmpeg -version`
   - **If you get "Application Control policy has blocked this file"**: See troubleshooting section below
   
   **Option B: Using Package Manager (Easier)**
   - If you have Chocolatey: `choco install ffmpeg`
   - If you have Scoop: `scoop install ffmpeg`
   - If you have winget: `winget install ffmpeg`
   
   **Option C: Alternative Download**
   - Go to https://github.com/BtbN/FFmpeg-Builds/releases
   - Download "ffmpeg-master-latest-win64-gpl.zip"
   - Extract and follow the same PATH steps as Option A

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

```bash
python main.py
```

## Your First Music Video

This application works with uploaded video and image files only. You can upload your media files and apply effects to them.

### Step 1: Load Your Media
- Click **"Load Video/Image"** and select your video or image file
- Supported formats: MP4, AVI, MOV, MKV, JPG, PNG
- Note: The application only works with uploaded files, not live camera feeds

### Step 2: Add Music
- Click **"Load Audio"** and select your music file
- The app will automatically detect the BPM
- If the BPM seems wrong, adjust it manually using the BPM spinner

### Step 3: Sync Audio
- Use the **"Audio Offset"** control to shift when the audio starts
- Toggle **"Use Video Audio"** if you want to keep original video sound
- Adjust **"Audio Mix"** slider to balance between video and uploaded audio

### Step 4: Add Effects
1. Navigate to a point in your timeline (click on the timeline or use the slider)
2. Select an effect from the dropdown (e.g., "Glitch", "Strobe")
3. Click **"Add Effect to Timeline"**
4. The effect will appear as a colored bar on the timeline

### Step 5: Preview
- Click **"Play"** to preview your video with effects applied
- Use the timeline to jump to different parts
- Enable **"Snap to Beat"** to automatically align effects with the music beats

### Step 6: Fine-tune
- Double-click an effect in the "Active Effects" list to jump to it
- Remove effects by selecting them and clicking **"Remove Selected"**
- Adjust timeline position and add more effects as needed

## Tips

- **Beat Snapping**: Enable "Snap to Beat" for perfectly timed effects
- **Effect Timing**: Effects are applied from the time you add them until the end of the effect duration
- **Preview Performance**: The preview uses lower resolution for smooth playback of uploaded videos
- **Multiple Effects**: You can stack multiple effects at the same time
- **Uploaded Files Only**: This application works exclusively with uploaded video and image files

## Troubleshooting

**"Failed to load video"**
- Check that the file format is supported
- Ensure the file isn't corrupted

**"Failed to load audio"**
- Make sure FFmpeg is installed and in your PATH
- Check that the audio file isn't corrupted

**"Application Control policy has blocked this file" (FFmpeg)**
This is Windows Defender Application Control (WDAC) or AppLocker blocking FFmpeg. Try these solutions in order:

1. **Unblock via File Properties** (Try this first):
   - Navigate to your FFmpeg `bin` folder in File Explorer
   - Right-click `ffmpeg.exe` → **Properties**
   - At the bottom, check **"Unblock"** → Click **OK**
   - Repeat for `ffplay.exe` and `ffprobe.exe`
   - Try `ffmpeg -version` again

2. **Unblock via PowerShell** (Run PowerShell as Administrator):
   ```powershell
   # Replace C:\ffmpeg\bin with your actual FFmpeg path
   Get-ChildItem "C:\ffmpeg\bin\*.exe" | Unblock-File
   ```

3. **Disable Windows Defender Application Control** (If you have admin rights):
   - Press `Win + R`, type `gpedit.msc`, press Enter
   - Navigate to: Computer Configuration → Administrative Templates → Windows Components → Windows Defender Application Control
   - Find "Turn on Windows Defender Application Control" and set it to **Disabled**
   - Restart your computer
   - If `gpedit.msc` doesn't work, you may need to enable Group Policy Editor first

4. **Check AppLocker Policies** (Run PowerShell as Administrator):
   ```powershell
   # Check if AppLocker is enabled
   Get-AppLockerPolicy -Effective
   
   # If policies exist, you may need to create an exception or disable AppLocker
   # To disable AppLocker service:
   Stop-Service -Name "AppIDSvc"
   Set-Service -Name "AppIDSvc" -StartupType Disabled
   ```

5. **Add FFmpeg to Windows Defender Exclusions**:
   - Open Windows Security (Windows Defender)
   - Go to **Virus & threat protection** → **Manage settings**
   - Scroll to **Exclusions** → **Add or remove exclusions**
   - Add your FFmpeg `bin` folder as an exclusion

6. **Check Windows Security Settings**:
   - Open Windows Security
   - Go to **App & browser control**
   - Under **Check apps and files**, set to **Warn** instead of **Block**
   - Under **SmartScreen for Microsoft Edge**, you can also adjust settings

7. **Run FFmpeg from a trusted location**:
   - Move FFmpeg to `C:\Program Files\ffmpeg\bin` (may require admin)
   - Or add FFmpeg folder to Windows trusted locations

8. **Sign FFmpeg with a certificate** (Advanced):
   - This requires creating a self-signed certificate and signing the executables
   - More complex but ensures Windows trusts the files

9. **Check for third-party security software**:
   - Some antivirus or security software may be blocking execution
   - Temporarily disable to test, then add FFmpeg to exclusions

**Note**: If you're on Windows 11, some security features are more strict. You may need to use Windows Security settings or Group Policy to allow the execution.

**Slow performance**
- Close other applications
- Use smaller video files for testing
- Reduce preview resolution in code if needed

**BPM detection seems wrong**
- Manually adjust the BPM value
- Try different audio analysis methods (future enhancement)
