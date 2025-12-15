# Video Player with Subtitles

## Download
👉 **Download the latest Windows executable**: [VideoPlayer.exe](https://github.com/YOUR_USERNAME/YOUR_REPO/actions)

## Features
- J = Previous video
- L = Next video  
- Q = Quit
- Automatic subtitle loading from `sub.txt`
- Letter videos first (a.mp4, b.mp4), then numbers (1.mp4, 2.mp4)

## How to Use
1. Download `VideoPlayer.exe` from the link above
2. Put it in your videos folder
3. Create a `sub.txt` file (optional)
4. Double-click `VideoPlayer.exe`

## For Developers
To build locally:
```bash
pip install -r requirements.txt
pyinstaller --onefile --name VideoPlayer player.py