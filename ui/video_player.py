import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import time
from ui.styles import *

class VideoPlayer(ctk.CTkFrame):
    def __init__(self, parent, title="Video", **kwargs):
        super().__init__(
            parent, 
            fg_color=BG_ELEVATED, 
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=ACCENT_PRIMARY,
            **kwargs
        )
        
        self.video_path = None
        self.cap = None
        self.is_playing = False
        self.is_paused = False
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 30
        self.playback_thread = None
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header with title
        header = ctk.CTkFrame(self, fg_color="transparent", height=48)
        header.grid(row=0, column=0, sticky="ew", padx=SPACE_MD, pady=(SPACE_MD, 0))
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)
        
        title_label = ctk.CTkLabel(
            header, 
            text=title, 
            font=FONT_H4,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        self.file_label = ctk.CTkLabel(
            header,
            text="No video loaded",
            font=FONT_CAPTION,
            text_color=TEXT_TERTIARY,
            anchor="w"
        )
        self.file_label.grid(row=1, column=0, sticky="w")
        
        # Video canvas with border
        self.canvas_frame = ctk.CTkFrame(
            self, 
            fg_color=BG_PRIMARY,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_THIN,
            border_color=BORDER_DEFAULT,
            height=500  # Larger height for better video display
        )
        self.canvas_frame.grid(row=1, column=0, sticky="nsew", padx=SPACE_MD, pady=SPACE_SM)
        self.canvas_frame.grid_propagate(False)  # Prevent shrinking/growing

        # Fixed display container to cap growth and center content
        self.display_container = ctk.CTkFrame(
            self.canvas_frame,
            fg_color="transparent",
            width=800,  # Max width cap
            height=600, # Max height cap
            corner_radius=RADIUS_MD
        )
        # Center the display container; we will update its size dynamically
        self.display_container.place(relx=0.5, rely=0.5, anchor="center")
        self.display_container.grid_propagate(False)

        # Placeholder label (shown when no video)
        self.placeholder_label = ctk.CTkLabel(
            self.display_container, 
            text="No video loaded", 
            font=FONT_BODY,
            text_color=TEXT_DISABLED
        )
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Video display label (shown when video is loaded)
        self.video_label = ctk.CTkLabel(
            self.display_container, 
            text="",
            width=800,
            height=600
        )
        self.video_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Controls
        controls_container = ctk.CTkFrame(self, fg_color="transparent")
        controls_container.grid(row=2, column=0, sticky="ew", padx=SPACE_MD, pady=(0, SPACE_MD))
        controls_container.grid_columnconfigure(1, weight=1)
        
        # Playback controls
        button_frame = ctk.CTkFrame(controls_container, fg_color="transparent")
        button_frame.grid(row=0, column=0, sticky="w")
        
        self.btn_play = ctk.CTkButton(
            button_frame, 
            text="▶", 
            width=HEIGHT_BUTTON_SM,
            height=HEIGHT_BUTTON_SM,
            command=self._toggle_play, 
            fg_color=BG_HOVER,
            hover_color=BORDER_DEFAULT,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY_FALLBACK, 14),
            corner_radius=RADIUS_SM,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_PRIMARY
        )
        self.btn_play.pack(side="left", padx=(0, SPACE_XS))
        
        self.btn_stop = ctk.CTkButton(
            button_frame, 
            text="■", 
            width=HEIGHT_BUTTON_SM,
            height=HEIGHT_BUTTON_SM,
            command=self._stop_video, 
            fg_color=BG_HOVER,
            hover_color=BORDER_DEFAULT,
            text_color=TEXT_PRIMARY,
            font=(FONT_FAMILY_FALLBACK, 14),
            corner_radius=RADIUS_SM,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_ERROR
        )
        self.btn_stop.pack(side="left")
        
        # Time display
        self.time_label = ctk.CTkLabel(
            controls_container, 
            text="00:00 / 00:00", 
            font=FONT_BODY_SMALL,
            text_color=TEXT_SECONDARY
        )
        self.time_label.grid(row=0, column=2, sticky="e", padx=(SPACE_SM, 0))
        
        # Timeline slider
        self.timeline_slider = ctk.CTkSlider(
            controls_container, 
            from_=0, 
            to=100, 
            command=self._seek_video,
            height=14,
            button_color=ACCENT_PRIMARY,
            button_hover_color=ACCENT_PRIMARY_HOVER,
            progress_color=ACCENT_PRIMARY,
            fg_color=BG_HOVER
        )
        self.timeline_slider.set(0)
        self.timeline_slider.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(SPACE_SM, 0))
        
    def load_video(self, video_path):
        """Load a video file for playback"""
        self._stop_video()
        
        if not video_path or video_path == "":
            return
            
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            self.file_label.configure(text="Error loading video", text_color=ACCENT_ERROR)
            return
            
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.current_frame = 0
        
        # Update UI
        import os
        filename = os.path.basename(video_path)
        self.file_label.configure(text=filename[:30] + "..." if len(filename) > 30 else filename, text_color=TEXT_SECONDARY)
        self.timeline_slider.configure(to=max(1, self.total_frames - 1))
        
        # Hide placeholder, show video
        self.placeholder_label.place_forget()
        
        # Display first frame
        self._display_frame()
        self._update_time_label()
        
    def _toggle_play(self):
        """Toggle play/pause state"""
        if not self.cap or not self.cap.isOpened():
            return
            
        if not self.is_playing:
            self.is_playing = True
            self.is_paused = False
            self.btn_play.configure(
                text="⏸",
                fg_color=ACCENT_PRIMARY,
                border_color=ACCENT_PRIMARY
            )
            self.playback_thread = threading.Thread(target=self._play_video, daemon=True)
            self.playback_thread.start()
        else:
            self.is_paused = not self.is_paused
            if self.is_paused:
                self.btn_play.configure(
                    text="▶",
                    fg_color=BG_HOVER,
                    border_color=BORDER_PRIMARY
                )
            else:
                self.btn_play.configure(
                    text="⏸",
                    fg_color=ACCENT_PRIMARY,
                    border_color=ACCENT_PRIMARY
                )
    
    def _stop_video(self):
        """Stop video playback"""
        self.is_playing = False
        self.is_paused = False
        self.current_frame = 0
        
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self._display_frame()
            
        self.btn_play.configure(
            text="▶",
            fg_color=BG_HOVER,
            border_color=BORDER_PRIMARY
        )
        self.timeline_slider.set(0)
        self._update_time_label()
    
    def _play_video(self):
        """Playback loop running in a separate thread"""
        frame_delay = 1.0 / self.fps
        
        while self.is_playing and self.cap and self.cap.isOpened():
            if not self.is_paused:
                ret, frame = self.cap.read()
                
                if not ret or self.current_frame >= self.total_frames - 1:
                    self.is_playing = False
                    self.after(0, lambda: self.btn_play.configure(
                        text="▶",
                        fg_color=BG_HOVER,
                        border_color=BORDER_PRIMARY
                    ))
                    self.after(0, self._stop_video)
                    break
                
                self.current_frame += 1
                self.after(0, self._display_current_frame, frame)
                self.after(0, lambda: self.timeline_slider.set(self.current_frame))
                self.after(0, self._update_time_label)
                
                time.sleep(frame_delay)
            else:
                time.sleep(0.1)
    
    def _display_frame(self):
        """Display the current frame"""
        if not self.cap or not self.cap.isOpened():
            return
            
        ret, frame = self.cap.read()
        if ret:
            self._display_current_frame(frame)
    
    def _display_current_frame(self, frame):
        """Display a given frame on the canvas"""
        if frame is None:
            return
            
        # Ensure placeholder is hidden once we have a frame
        try:
            self.placeholder_label.place_forget()
        except Exception:
            pass

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Get canvas dimensions
        canvas_width = self.canvas_frame.winfo_width()
        canvas_height = self.canvas_frame.winfo_height()
        
        # Use larger defaults if not yet rendered
        if canvas_width <= 1:
            canvas_width = 700
        if canvas_height <= 1:
            canvas_height = 500
        
        # Calculate aspect ratio preserving dimensions
        h, w = frame_rgb.shape[:2]
        aspect = w / h
        
        # Minimal padding to maximize video size
        padding = 10
        available_width = canvas_width - (padding * 2)
        available_height = canvas_height - (padding * 2)
        
        # Set maximum dimensions to prevent excessive growth (display_container caps)
        max_width = 800
        max_height = 600
        
        # Limit available space to maximum dimensions
        available_width = min(available_width, max_width)
        available_height = min(available_height, max_height)
        
        # Calculate new dimensions maintaining aspect ratio
        # Scale to fill as much space as possible
        if available_width / available_height > aspect:
            # Limited by height - use full height
            new_height = available_height
            new_width = int(new_height * aspect)
        else:
            # Limited by width - use full width
            new_width = available_width
            new_height = int(new_width / aspect)
        
        # Resize frame
        frame_resized = cv2.resize(frame_rgb, (new_width, new_height), interpolation=cv2.INTER_AREA)
        img = Image.fromarray(frame_resized)
        photo = ImageTk.PhotoImage(image=img)
        
        # Update display container size and center
        self.display_container.configure(width=max_width, height=max_height)
        self.display_container.place_configure(relx=0.5, rely=0.5)

        # Update video label to centered image without resizing the container
        self.video_label.configure(image=photo, text="", width=new_width, height=new_height)
        self.video_label.image = photo
    
    def _seek_video(self, value):
        """Seek to a specific frame"""
        if not self.cap or not self.cap.isOpened():
            return
            
        frame_num = int(value)
        self.current_frame = frame_num
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        
        if not self.is_playing or self.is_paused:
            self._display_frame()
            
        self._update_time_label()
    
    def _update_time_label(self):
        """Update the time display label"""
        if not self.cap or not self.cap.isOpened():
            self.time_label.configure(text="00:00 / 00:00")
            return
            
        current_sec = self.current_frame / self.fps
        total_sec = self.total_frames / self.fps
        
        current_time = f"{int(current_sec // 60):02d}:{int(current_sec % 60):02d}"
        total_time = f"{int(total_sec // 60):02d}:{int(total_sec % 60):02d}"
        
        self.time_label.configure(text=f"{current_time} / {total_time}")
    
    def clear(self):
        """Clear the video player"""
        self._stop_video()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_path = None
        self.file_label.configure(text="No video loaded", text_color=TEXT_TERTIARY)
        self.video_label.configure(image="", text="")
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor="center")
        self.timeline_slider.set(0)
        self.time_label.configure(text="00:00 / 00:00")
        
    def load_video(self, video_path):
        """Load a video file for playback"""
        self._stop_video()
        
        if not video_path or video_path == "":
            return
            
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        
        if not self.cap.isOpened():
            self.video_label.configure(text="Error: Cannot open video")
            return
            
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        self.current_frame = 0
        
        # Update timeline
        self.timeline_slider.configure(to=max(1, self.total_frames - 1))
        
        # Display first frame
        self._display_frame()
        self._update_time_label()
        
    def _toggle_play(self):
        """Toggle play/pause state"""
        if not self.cap or not self.cap.isOpened():
            return
            
        if not self.is_playing:
            self.is_playing = True
            self.is_paused = False
            self.btn_play.configure(text="⏸")
            self.playback_thread = threading.Thread(target=self._play_video, daemon=True)
            self.playback_thread.start()
        else:
            self.is_paused = not self.is_paused
            self.btn_play.configure(text="▶" if self.is_paused else "⏸")
    
    def _stop_video(self):
        """Stop video playback"""
        self.is_playing = False
        self.is_paused = False
        self.current_frame = 0
        
        if self.cap and self.cap.isOpened():
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self._display_frame()
            
        self.btn_play.configure(text="▶")
        self.timeline_slider.set(0)
        self._update_time_label()
    
    def _play_video(self):
        """Playback loop running in a separate thread"""
        frame_delay = 1.0 / self.fps
        
        while self.is_playing and self.cap and self.cap.isOpened():
            if not self.is_paused:
                ret, frame = self.cap.read()
                
                if not ret or self.current_frame >= self.total_frames - 1:
                    # End of video
                    self.is_playing = False
                    self.after(0, lambda: self.btn_play.configure(text="▶"))
                    self.after(0, self._stop_video)
                    break
                
                self.current_frame += 1
                self.after(0, self._display_current_frame, frame)
                self.after(0, lambda: self.timeline_slider.set(self.current_frame))
                self.after(0, self._update_time_label)
                
                time.sleep(frame_delay)
            else:
                time.sleep(0.1)
    
    def _display_frame(self):
        """Display the current frame"""
        if not self.cap or not self.cap.isOpened():
            return
            
        ret, frame = self.cap.read()
        if ret:
            self._display_current_frame(frame)
    
    def _display_current_frame(self, frame):
        """Display a given frame on the canvas"""
        if frame is None:
            return
            
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Get canvas size
        canvas_width = self.canvas_frame.winfo_width()
        canvas_height = self.canvas_frame.winfo_height()
        
        # Use minimum size if canvas not yet rendered
        if canvas_width <= 1:
            canvas_width = 320
        if canvas_height <= 1:
            canvas_height = 240
            
        # Resize frame to fit canvas while maintaining aspect ratio
        h, w = frame_rgb.shape[:2]
        aspect = w / h
        
        if canvas_width / canvas_height > aspect:
            new_height = canvas_height - 20
            new_width = int(new_height * aspect)
        else:
            new_width = canvas_width - 20
            new_height = int(new_width / aspect)
        
        frame_resized = cv2.resize(frame_rgb, (new_width, new_height))
        
        # Convert to PhotoImage
        img = Image.fromarray(frame_resized)
        photo = ImageTk.PhotoImage(image=img)
        
        # Update label
        self.video_label.configure(image=photo, text="")
        self.video_label.image = photo  # Keep a reference
    
    def _seek_video(self, value):
        """Seek to a specific frame"""
        if not self.cap or not self.cap.isOpened():
            return
            
        frame_num = int(value)
        self.current_frame = frame_num
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
        
        if not self.is_playing or self.is_paused:
            self._display_frame()
            
        self._update_time_label()
    
    def _update_time_label(self):
        """Update the time display label"""
        if not self.cap or not self.cap.isOpened():
            self.time_label.configure(text="00:00 / 00:00")
            return
            
        current_sec = self.current_frame / self.fps
        total_sec = self.total_frames / self.fps
        
        current_time = f"{int(current_sec // 60):02d}:{int(current_sec % 60):02d}"
        total_time = f"{int(total_sec // 60):02d}:{int(total_sec % 60):02d}"
        
        self.time_label.configure(text=f"{current_time} / {total_time}")
    
    def clear(self):
        """Clear the video player"""
        self._stop_video()
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_path = None
        self.video_label.configure(image="", text="No Video Loaded")
        self.timeline_slider.set(0)
        self.time_label.configure(text="00:00 / 00:00")
