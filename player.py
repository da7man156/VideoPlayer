import os
import cv2
import sys
import numpy as np

class VideoPlayer:
    def __init__(self, folder_path, subtitle_file="sub.txt"):
        self.folder_path = folder_path
        self.subtitle_file = subtitle_file
        self.video_files = []
        self.subtitles = {}
        self.current_index = 0
        self.load_videos()
        self.load_subtitles()
        
        self.window_name = "Video Player"
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        
    def custom_sort_key(self, filename):
        name = os.path.splitext(filename)[0]
        if name.isalpha() and len(name) == 1:
            return (0, name.lower())
        elif name.isdigit():
            return (1, int(name))
        else:
            return (2, name)
    
    def load_videos(self):
        files = [f for f in os.listdir(self.folder_path) if f.endswith('.mp4')]
        files.sort(key=self.custom_sort_key)
        self.video_files = files
        
        if not self.video_files:
            print("No .mp4 files found.")
            sys.exit(1)
            
        print(f"Found {len(self.video_files)} videos")
        print("Controls: J = previous, L = next, Q = quit")
    
    def load_subtitles(self):
        if not os.path.exists(self.subtitle_file):
            print(f"Warning: '{self.subtitle_file}' not found.")
            return
            
        with open(self.subtitle_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        for line in lines:
            if '-' in line:
                parts = line.split('-', 1)
                if len(parts) == 2:
                    index_str = parts[0].strip()
                    text = parts[1].strip()
                    self.subtitles[index_str] = text
        
        print(f"Loaded {len(self.subtitles)} subtitles")
    
    def get_video_index(self):
        current_video = self.video_files[self.current_index]
        return os.path.splitext(current_video)[0]
    
    def get_current_subtitle(self):
        video_index = self.get_video_index()
        return self.subtitles.get(video_index, "")
    
    def wrap_text(self, text, font, font_scale, thickness, max_width):
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            text_size = cv2.getTextSize(test_line, font, font_scale, thickness)[0]
            
            if text_size[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
            
        return lines
    
    def add_subtitle_to_frame(self, frame, subtitle_text):
        if not subtitle_text:
            return frame
            
        height, width = frame.shape[:2]
        font_scale = width / 1400
        thickness = max(1, int(font_scale * 2))
        font = cv2.FONT_HERSHEY_SIMPLEX
        max_text_width = int(width * 0.8)
        
        wrapped_lines = self.wrap_text(subtitle_text, font, font_scale, thickness, max_text_width)
        
        line_height = cv2.getTextSize("Test", font, font_scale, thickness)[0][1]
        total_text_height = line_height * len(wrapped_lines) + 10 * (len(wrapped_lines) - 1)
        
        text_y_start = height - 40 - total_text_height
        padding = 15
        bg_top_left = (int(width * 0.1) - padding, text_y_start - padding)
        bg_bottom_right = (int(width * 0.9) + padding, height - 20 + padding)
        
        overlay = frame.copy()
        cv2.rectangle(overlay, bg_top_left, bg_bottom_right, (0, 0, 0), -1)
        
        alpha = 0.7
        frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
        
        for i, line in enumerate(wrapped_lines):
            text_size = cv2.getTextSize(line, font, font_scale, thickness)[0]
            text_x = (width - text_size[0]) // 2
            text_y = text_y_start + i * (line_height + 10)
            
            cv2.putText(frame, line, (text_x, text_y), font, font_scale, (255, 255, 255), thickness)
        
        return frame
    
    def play_current_video(self):
        if self.current_index < 0:
            self.current_index = 0
        elif self.current_index >= len(self.video_files):
            self.current_index = len(self.video_files) - 1
            
        current_video = os.path.join(self.folder_path, self.video_files[self.current_index])
        cap = cv2.VideoCapture(current_video)
        
        if not cap.isOpened():
            print(f"Error: Could not open video {current_video}")
            return
        
        current_subtitle = self.get_current_subtitle()
        print(f"Playing: {self.video_files[self.current_index]} - {current_subtitle}")
        
        last_frame = None
        video_ended = False
        
        while True:
            if not video_ended:
                ret, frame = cap.read()
                
                if ret:
                    last_frame = frame.copy()
                    frame_with_subtitle = self.add_subtitle_to_frame(frame, current_subtitle)
                    cv2.imshow(self.window_name, frame_with_subtitle)
                else:
                    video_ended = True
                    if last_frame is not None:
                        frame_with_subtitle = self.add_subtitle_to_frame(last_frame, current_subtitle)
                        cv2.imshow(self.window_name, frame_with_subtitle)
                    else:
                        black_frame = np.zeros((480, 640, 3), dtype=np.uint8)
                        frame_with_subtitle = self.add_subtitle_to_frame(black_frame, current_subtitle)
                        cv2.imshow(self.window_name, frame_with_subtitle)
            
            key = cv2.waitKey(25) & 0xFF
            
            if key == ord('j') or key == ord('J'):
                cap.release()
                self.current_index = max(0, self.current_index - 1)
                return
            elif key == ord('l') or key == ord('L'):
                cap.release()
                self.current_index = min(len(self.video_files) - 1, self.current_index + 1)
                return
            elif key == ord('q') or key == ord('Q') or key == 27:
                cap.release()
                cv2.destroyAllWindows()
                sys.exit(0)
    
    def run(self):
        while True:
            self.play_current_video()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python player.py <folder_path> [subtitle_file]")
        print("Example: python player.py videos")
        print("Or: python player.py videos subtitles.txt")
        sys.exit(1)
    
    folder_path = sys.argv[1]
    subtitle_file = sys.argv[2] if len(sys.argv) > 2 else "sub.txt"
    
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist.")
        sys.exit(1)
    
    player = VideoPlayer(folder_path, subtitle_file)
    player.run()