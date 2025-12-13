import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import time
import os
import shutil
import psutil
from ui.styles import *
from core.engine import VideoEngine
from ui.components import InfoCard, EffectCard, SectionHeader, StatusIndicator
from ui.video_player import VideoPlayer
from ui.graph import RealTimeGraph 
from utils.logger import log 

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class VideoProcessingApp(ctk.CTk):
    
    def __init__(self):
        super().__init__()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.cpu_count = os.cpu_count() or 4
        self.total_ram_gb = round(psutil.virtual_memory().total / (1024**3))
        self.max_workers = max(1, self.cpu_count - 1) 
        self.max_buffer_slots = min(int((self.total_ram_gb * 0.25 * 1024) / 6), 300)

        self.title("LuminaFlow")
        self.geometry("1600x900")
        self.minsize(1400, 800)
        self.configure(fg_color=BG_PRIMARY)
        
        self.engine = VideoEngine()
        self.selected_file = ""
        self.last_output_file = ""
        self.active_effects = []
        self.ui_is_processing = False 
        self.effect_cards = {} 

        self.grid_columnconfigure(1, weight=1) 
        self.grid_rowconfigure(0, weight=1)    

        self._build_sidebar()
        self._build_main_content()
        
        self.after(500, self._update_metrics)
        log.info("✓ LuminaFlow initialized successfully")

    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, 
            width=320,
            corner_radius=0,
            fg_color=BG_SECONDARY,
            border_width=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        sidebar_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            scrollbar_button_color=BG_HOVER,
            scrollbar_button_hover_color=BORDER_DEFAULT
        )
        sidebar_scroll.pack(fill="both", expand=True, padx=SPACE_MD, pady=SPACE_MD)

        brand_frame = ctk.CTkFrame(
            sidebar_scroll,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=ACCENT_PRIMARY
        )
        brand_frame.pack(fill="x", pady=(0, SPACE_XL), padx=4)
        
        brand_inner = ctk.CTkFrame(brand_frame, fg_color="transparent")
        brand_inner.pack(fill="x", padx=SPACE_MD, pady=SPACE_MD)
        
        logo_label = ctk.CTkLabel(
            brand_inner,
            text="✦ LuminaFlow",
            font=FONT_HERO,
            text_color=TEXT_PRIMARY
        )
        logo_label.pack(anchor="w")
        
        system_info = ctk.CTkLabel(
            brand_inner,
            text=f"{self.cpu_count} cores • {self.total_ram_gb}GB RAM",
            font=FONT_CAPTION,
            text_color=ACCENT_INFO
        )
        system_info.pack(anchor="w", pady=(SPACE_XS, 0))

        self.status_indicator = StatusIndicator(sidebar_scroll, status="idle")
        self.status_indicator.pack(fill="x", pady=(0, SPACE_XL))

        SectionHeader(
            sidebar_scroll,
            title="Input",
            description="Select video file to process"
        ).pack(fill="x", pady=(0, SPACE_MD))
        
        self.btn_browse = ctk.CTkButton(
            sidebar_scroll,
            text="📁  Choose Video",
            command=self._select_file,
            height=HEIGHT_BUTTON_LG,
            fg_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            font=FONT_BODY,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=ACCENT_PRIMARY
        )
        self.btn_browse.pack(fill="x", pady=(0, SPACE_SM), padx=4)
        
        self.lbl_file = ctk.CTkLabel(
            sidebar_scroll,
            text="No file selected",
            text_color=TEXT_TERTIARY,
            font=FONT_BODY_SMALL,
            wraplength=280,
            anchor="w",
            justify="left"
        )
        self.lbl_file.pack(fill="x", pady=(0, SPACE_XL))

        SectionHeader(
            sidebar_scroll,
            title="Quick Presets",
            description="One-click effect combinations"
        ).pack(fill="x", pady=(0, SPACE_MD))
        
        presets = [
            ("🎬 Cinematic", ["HDR", "Vignette"], ACCENT_PRIMARY, BORDER_PRIMARY),
            ("📜 Vintage", ["Sepia", "Vignette"], ACCENT_WARNING, BORDER_WARNING),
            ("🖍️ Sketch", ["Sketch", "Contrast"], ACCENT_INFO, BORDER_INFO),
            ("🔍 Enhance", ["Denoise", "Sharpen"], ACCENT_SUCCESS, BORDER_SUCCESS)
        ]
        
        for name, filters, color, border_color in presets:
            btn = ctk.CTkButton(
                sidebar_scroll,
                text=name,
                command=lambda f=filters: self._apply_preset(f),
                fg_color="transparent",
                hover_color=BG_HOVER,
                text_color=TEXT_SECONDARY,
                font=FONT_BODY,
                height=HEIGHT_BUTTON_MD,
                corner_radius=RADIUS_MD,
                border_width=BORDER_WIDTH_MEDIUM,
                border_color=border_color,
                anchor="w"
            )
            btn.pack(fill="x", pady=(0, SPACE_SM), padx=4)

        SectionHeader(
            sidebar_scroll,
            title="Performance",
            description="Optimize processing parameters"
        ).pack(fill="x", pady=(SPACE_XL, SPACE_MD))
        
        worker_frame = ctk.CTkFrame(
            sidebar_scroll,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_INFO
        )
        worker_frame.pack(fill="x", pady=(0, SPACE_MD), padx=4)
        
        worker_inner = ctk.CTkFrame(worker_frame, fg_color="transparent")
        worker_inner.pack(fill="x", padx=SPACE_MD, pady=SPACE_MD)
        
        worker_header = ctk.CTkFrame(worker_inner, fg_color="transparent")
        worker_header.pack(fill="x", pady=(0, SPACE_SM))
        worker_header.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            worker_header,
            text="Worker Threads",
            font=FONT_BODY_SMALL,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).grid(row=0, column=0, sticky="w")
        
        self.lbl_workers = ctk.CTkLabel(
            worker_header,
            text="2",
            font=FONT_BODY_SMALL,
            text_color=ACCENT_PRIMARY,
            anchor="e"
        )
        self.lbl_workers.grid(row=0, column=1, sticky="e")
        
        self.slider_workers = ctk.CTkSlider(
            worker_inner,
            from_=1,
            to=self.max_workers,
            number_of_steps=self.max_workers-1,
            command=self._update_worker_label,
            button_color=ACCENT_PRIMARY,
            button_hover_color=ACCENT_PRIMARY_HOVER,
            progress_color=ACCENT_PRIMARY,
            fg_color=BG_HOVER
        )
        self.slider_workers.set(max(1, self.max_workers // 2))
        self.slider_workers.pack(fill="x")
        
        buffer_frame = ctk.CTkFrame(
            sidebar_scroll,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_SUCCESS
        )
        buffer_frame.pack(fill="x", pady=(0, SPACE_MD), padx=4)
        
        buffer_inner = ctk.CTkFrame(buffer_frame, fg_color="transparent")
        buffer_inner.pack(fill="x", padx=SPACE_MD, pady=SPACE_MD)
        
        buffer_header = ctk.CTkFrame(buffer_inner, fg_color="transparent")
        buffer_header.pack(fill="x", pady=(0, SPACE_SM))
        buffer_header.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            buffer_header,
            text="Buffer Size",
            font=FONT_BODY_SMALL,
            text_color=TEXT_SECONDARY,
            anchor="w"
        ).grid(row=0, column=0, sticky="w")
        
        self.lbl_buffer = ctk.CTkLabel(
            buffer_header,
            text="30 frames",
            font=FONT_BODY_SMALL,
            text_color=ACCENT_PRIMARY,
            anchor="e"
        )
        self.lbl_buffer.grid(row=0, column=1, sticky="e")
        
        self.slider_buffer = ctk.CTkSlider(
            buffer_inner,
            from_=10,
            to=self.max_buffer_slots,
            number_of_steps=20,
            command=self._update_buffer_label,
            button_color=ACCENT_PRIMARY,
            button_hover_color=ACCENT_PRIMARY_HOVER,
            progress_color=ACCENT_PRIMARY,
            fg_color=BG_HOVER
        )
        self.slider_buffer.set(30)
        self.slider_buffer.pack(fill="x")
        
        self._update_worker_label(self.slider_workers.get())
        self._update_buffer_label(self.slider_buffer.get())

    def _build_main_content(self):
        self.main_area = ctk.CTkFrame(self, fg_color="transparent")
        self.main_area.grid(row=0, column=1, sticky="nsew")
        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_rowconfigure(0, weight=1)
        
        content_scroll = ctk.CTkScrollableFrame(
            self.main_area,
            fg_color="transparent",
            scrollbar_button_color=BG_HOVER,
            scrollbar_button_hover_color=BORDER_DEFAULT
        )
        content_scroll.grid(row=0, column=0, sticky="nsew", padx=SPACE_LG, pady=SPACE_LG)
        content_scroll.grid_columnconfigure(0, weight=2)
        content_scroll.grid_columnconfigure(1, weight=1)

        SectionHeader(
            content_scroll,
            title="Video Preview",
            description="Compare input and processed output"
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, SPACE_MD))
        
        video_row = ctk.CTkFrame(content_scroll, fg_color="transparent")
        video_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, SPACE_XL))
        video_row.grid_columnconfigure(0, weight=1)
        video_row.grid_columnconfigure(1, weight=1)
        
        input_container = ctk.CTkFrame(video_row, fg_color="transparent")
        input_container.grid(row=0, column=0, sticky="nsew", padx=(0, SPACE_MD))
        input_container.grid_rowconfigure(0, weight=1)
        input_container.grid_columnconfigure(0, weight=1)
        
        self.input_player = VideoPlayer(input_container, title="Input")
        self.input_player.grid(row=0, column=0, sticky="nsew", ipady=50)
        
        output_container = ctk.CTkFrame(video_row, fg_color="transparent")
        output_container.grid(row=0, column=1, sticky="nsew", padx=(SPACE_MD, 0))
        output_container.grid_rowconfigure(0, weight=1)
        output_container.grid_columnconfigure(0, weight=1)
        
        self.output_player = VideoPlayer(output_container, title="Output")
        self.output_player.grid(row=0, column=0, sticky="nsew", ipady=50)
        
        self.btn_save_output = ctk.CTkButton(
            output_container,
            text="💾 Save Output...",
            height=HEIGHT_BUTTON_MD,
            font=FONT_BODY,
            command=self._save_output,
            fg_color=ACCENT_SUCCESS,
            hover_color="#3DA80F",
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_SUCCESS
        )
        self.btn_save_output.grid(row=1, column=0, sticky="ew", pady=(SPACE_MD, 0))
        self.btn_save_output.configure(state="disabled")

        effects_section = ctk.CTkFrame(content_scroll, fg_color="transparent")
        effects_section.grid(row=2, column=0, sticky="nsew", pady=(0, SPACE_XL), padx=(0, SPACE_MD))
        
        SectionHeader(
            effects_section,
            title="Effects Studio",
            description="Select and combine visual effects"
        ).pack(fill="x", pady=(0, SPACE_MD))
        
        effects_container = ctk.CTkFrame(
            effects_section,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_PRIMARY
        )
        effects_container.pack(fill="both", expand=True)
        
        self.tab_view = ctk.CTkTabview(
            effects_container,
            fg_color="transparent",
            segmented_button_fg_color=BG_HOVER,
            segmented_button_selected_color=ACCENT_PRIMARY,
            segmented_button_selected_hover_color=ACCENT_PRIMARY_HOVER,
            segmented_button_unselected_color=BG_HOVER,
            segmented_button_unselected_hover_color=BORDER_DEFAULT,
            text_color=TEXT_SECONDARY,
            text_color_disabled=TEXT_DISABLED
        )
        self.tab_view.pack(fill="both", expand=True, padx=SPACE_MD, pady=SPACE_MD)
        
        tab_enhance = self.tab_view.add("Enhancement")
        tab_artistic = self.tab_view.add("Artistic")
        tab_lens = self.tab_view.add("Lens & FX")
        
        effects_data = {
            "Enhancement": [
                ("Sharpen", "⚡"),
                ("Denoise", "✨"),
                ("HDR", "☀"),
                ("Contrast", "◐")
            ],
            "Artistic": [
                ("Sepia", "🎨"),
                ("Emboss", "⬜"),
                ("Invert", "🔄"),
                ("Sketch", "✏")
            ],
            "Lens & FX": [
                ("Vignette", "⬤"),
                ("Edge Detect", "🔍")
            ]
        }
        
        for tab_name, effects in effects_data.items():
            tab = self.tab_view.tab(tab_name)
            
            effects_grid = ctk.CTkFrame(tab, fg_color="transparent")
            effects_grid.pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)
            
            for i in range(4):
                effects_grid.grid_columnconfigure(i, weight=1, uniform="effects")
            
            row, col = 0, 0
            for effect_name, icon in effects:
                card = EffectCard(
                    effects_grid,
                    text=effect_name,
                    icon=icon,
                    command=self._update_effects
                )
                card.grid(row=row, column=col, padx=SPACE_SM, pady=SPACE_SM, sticky="ew")
                self.effect_cards[effect_name] = card
                
                col += 1
                if col > 3:
                    col = 0
                    row += 1

        metrics_section = ctk.CTkFrame(content_scroll, fg_color="transparent")
        metrics_section.grid(row=2, column=1, sticky="nsew", pady=(0, SPACE_XL), padx=(SPACE_MD, 0))
        
        SectionHeader(
            metrics_section,
            title="Performance",
            description="Real-time statistics"
        ).pack(fill="x", pady=(0, SPACE_MD))
        
        self.card_time = InfoCard(
            metrics_section,
            title="Processing Time",
            value="0.0s",
            icon="⏱",
            color=ACCENT_INFO
        )
        self.card_time.pack(fill="x", pady=(0, SPACE_MD))
        
        self.card_fps = InfoCard(
            metrics_section,
            title="Frames/Second",
            value="0",
            icon="📊",
            color=ACCENT_SUCCESS
        )
        self.card_fps.pack(fill="x", pady=(0, SPACE_MD))
        
        self.graph_frame = RealTimeGraph(metrics_section, title="Processing Speed")
        self.graph_frame.pack(fill="both", expand=True)

        SectionHeader(
            content_scroll,
            title="Processing Control",
            description="Monitor and control video processing"
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(SPACE_XL, SPACE_MD))
        
        action_bar = ctk.CTkFrame(
            content_scroll,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_PRIMARY
        )
        action_bar.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(0, SPACE_MD))
        
        action_inner = ctk.CTkFrame(action_bar, fg_color="transparent")
        action_inner.pack(fill="both", expand=True, padx=SPACE_LG, pady=SPACE_LG)
        action_inner.grid_columnconfigure(0, weight=1)
        
        self.progress_bar = ctk.CTkProgressBar(
            action_inner,
            height=8,
            corner_radius=RADIUS_SM,
            progress_color=ACCENT_PRIMARY,
            fg_color=BG_HOVER
        )
        self.progress_bar.grid(row=0, column=0, sticky="ew", pady=(0, SPACE_MD))
        self.progress_bar.set(0)
        
        console_header = ctk.CTkLabel(
            action_inner,
            text="Activity Log",
            font=FONT_BODY_SMALL,
            text_color=TEXT_TERTIARY,
            anchor="w"
        )
        console_header.grid(row=1, column=0, sticky="w", pady=(0, SPACE_XS))
        
        self.console = ctk.CTkTextbox(
            action_inner,
            height=80,
            fg_color=BG_PRIMARY,
            text_color=TEXT_SECONDARY,
            font=FONT_MONO,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_DEFAULT,
            corner_radius=RADIUS_MD,
            wrap="word"
        )
        self.console.grid(row=2, column=0, sticky="ew", pady=(0, SPACE_MD))
        self.console.insert("0.0", f"✓ System initialized | {self.cpu_count} cores available\n")
        self.console.configure(state="disabled")
        
        self.btn_start = ctk.CTkButton(
            action_inner,
            text="▶ START PROCESSING",
            height=HEIGHT_BUTTON_LG,
            font=FONT_H3,
            command=self._toggle_processing,
            fg_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_PRIMARY
        )
        self.btn_start.grid(row=3, column=0, sticky="ew")

    # ============================================================================
    # EVENT HANDLERS & LOGIC
    # ============================================================================

    def _on_close(self):
        """Clean shutdown with video player cleanup"""
        if self.engine.is_running:
            if messagebox.askokcancel("Quit", "Processing is active. Stop engine?"):
                self.engine.stop()
                self.input_player.clear()
                self.output_player.clear()
                self.destroy()
        else:
            self.input_player.clear()
            self.output_player.clear()
            self.destroy()

    def _apply_preset(self, filters):
        """Apply a preset combination of effects"""
        self.log(f"✓ Applying preset with filters: {', '.join(filters)}")
        
        # Deactivate all current effects
        for card in self.effect_cards.values():
            if card.is_active:
                card._on_click()
        
        # Activate preset effects
        for name in filters:
            if name in self.effect_cards:
                card = self.effect_cards[name]
                if not card.is_active:
                    card._on_click()
        
        self._update_effects()

    def _update_worker_label(self, value):
        """Update worker thread label"""
        self.lbl_workers.configure(text=str(int(value)))

    def _update_buffer_label(self, value):
        """Update buffer size label"""
        self.lbl_buffer.configure(text=f"{int(value)} frames")

    def _select_file(self):
        """Handle file selection"""
        filename = filedialog.askopenfilename(
            title="Select Video File",
            filetypes=[
                ("Video Files", "*.mp4 *.avi *.mov *.mkv"),
                ("All Files", "*.*")
            ]
        )
        
        if filename:
            self.selected_file = filename
            display_name = os.path.basename(filename)
            self.lbl_file.configure(text=display_name if len(display_name) <= 40 else display_name[:37] + "...")
            self.log(f"✓ Video selected: {display_name}")
            self.btn_start.configure(text="START PROCESSING")
            self.graph_frame.reset()
            self.status_indicator.set_status("idle")
            
            # Load into input player
            self.input_player.load_video(filename)
            self.output_player.clear()

    def _update_effects(self):
        """Update active effects list"""
        self.active_effects = [
            name for name, card in self.effect_cards.items() 
            if card.get() == 1
        ]
        
        if self.active_effects:
            self.log(f"→ Active effects: {', '.join(self.active_effects)}")
        else:
            self.log("→ No effects selected")

    def _toggle_processing(self):
        """Toggle video processing on/off"""
        if not self.ui_is_processing:
            # Start processing
            if not self.selected_file:
                self.log("✕ No video selected", "error")
                messagebox.showwarning("No Video", "Please select a video file first.")
                return
            
            if not self.active_effects:
                response = messagebox.askyesno(
                    "No Effects",
                    "No effects are selected. Process anyway?"
                )
                if not response:
                    return
            
            output_file = os.path.splitext(self.selected_file)[0] + "_processed.mp4"
            workers = int(self.slider_workers.get())
            buffer = int(self.slider_buffer.get())
            
            self.log("⚙ Initializing processing engine...")
            self.status_indicator.set_status("processing")
            threading.Thread(target=self._run_engine, args=(output_file, workers, buffer), daemon=True).start()
            
            self.ui_is_processing = True
            self.btn_start.configure(
                text="⏹ STOP PROCESSING",
                fg_color=ACCENT_ERROR,
                hover_color="#DC1F2E",
                border_color=BORDER_ERROR
            )
            self.progress_bar.configure(mode="indeterminate")
            self.progress_bar.start()
            self.graph_frame.reset()
        else:
            # Stop processing
            self.log("⚠ Stopping engine...")
            self.engine.stop()
            self._reset_ui_state()

    def _run_engine(self, output, workers, buffer):
        """Run processing engine in background thread"""
        try:
            self.engine.start(
                self.selected_file,
                output,
                workers,
                buffer,
                self.active_effects
            )
            self.log("✓ Processing pipeline active")
        except Exception as e:
            self.log(f"✕ Error: {str(e)}", "error")
            self.after(0, self._reset_ui_state)

    def _update_metrics(self):
        """Update performance metrics in real-time"""
        if self.ui_is_processing:
            is_alive = self.engine.check_health()
            
            if is_alive:
                elapsed, fps, frames = self.engine.get_progress()
                self.card_time.update_value(f"{elapsed:.1f}s")
                self.card_fps.update_value(f"{int(fps)}")
                self.graph_frame.update_graph(elapsed, fps)
            else:
                self.log("✓ Processing completed successfully!")
                self.engine.stop()
                self.status_indicator.set_status("complete")
                
                # Load processed video
                if self.selected_file:
                    output_file = os.path.splitext(self.selected_file)[0] + "_processed.mp4"
                    if os.path.exists(output_file):
                        self.output_player.load_video(output_file)
                        self.last_output_file = output_file
                        self.btn_save_output.configure(state="normal")
                        self.log(f"✓ Output saved: {os.path.basename(output_file)}")
                
                self._reset_ui_state()
        
        self.after(500, self._update_metrics)

    def _reset_ui_state(self):
        """Reset UI to idle state"""
        self.ui_is_processing = False
        self.btn_start.configure(
            text="▶ START PROCESSING",
            fg_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            border_color=BORDER_PRIMARY
        )
        self.progress_bar.stop()
        self.progress_bar.set(0)
        
        if not self.engine.is_running:
            self.status_indicator.set_status("idle")

    def _save_output(self):
        """Prompt for directory and save/copy the processed output there."""
        if not self.last_output_file or not os.path.exists(self.last_output_file):
            self.log("✕ No processed output to save", "error")
            return
        target_dir = filedialog.askdirectory(title="Select folder to save output")
        if not target_dir:
            self.log("↩ Save canceled")
            return
        try:
            base_name = os.path.basename(self.last_output_file)
            dest_path = os.path.join(target_dir, base_name)
            shutil.copy2(self.last_output_file, dest_path)
            self.log(f"✓ Output copied to: {dest_path}")
        except Exception as e:
            self.log(f"✕ Failed to save output: {e}", "error")

    def log(self, message, level="info"):
        """Log message to console"""
        if level == "error":
            log.error(message)
        else:
            log.info(message)
        
        timestamp = time.strftime("%H:%M:%S")
        self.console.configure(state="normal")
        self.console.insert("end", f"[{timestamp}] {message}\n")
        self.console.see("end")
        self.console.configure(state="disabled")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    app = VideoProcessingApp()
    app.mainloop()