import customtkinter as ctk
from ui.video_player import VideoPlayer
from ui.styles import *

class InfoCard(ctk.CTkFrame):
    def __init__(self, parent, title, value="0", icon="", color=ACCENT_PRIMARY, **kwargs):
        super().__init__(
            parent,
            fg_color="transparent",
            **kwargs
        )
        
        self.card = ctk.CTkFrame(
            self,
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=color
        )
        self.card.pack(fill="both", expand=True, padx=2, pady=2)
        
        self.card.grid_columnconfigure(0, weight=1)
        self.card.grid_rowconfigure(1, weight=1)
        
        container = ctk.CTkFrame(self.card, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew", padx=SPACE_MD, pady=SPACE_MD)
        container.grid_columnconfigure(0, weight=1)
        
        header_frame = ctk.CTkFrame(container, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        if icon:
            icon_label = ctk.CTkLabel(
                header_frame, 
                text=icon, 
                font=(FONT_FAMILY_FALLBACK, 16),
                text_color=color,
                width=24
            )
            icon_label.grid(row=0, column=0, sticky="w", padx=(0, SPACE_SM))
        
        self.lbl_title = ctk.CTkLabel(
            header_frame, 
            text=title.upper(), 
            font=FONT_CAPTION,
            text_color=TEXT_TERTIARY,
            anchor="w"
        )
        self.lbl_title.grid(row=0, column=1, sticky="w")
        
        self.lbl_value = ctk.CTkLabel(
            container, 
            text=value, 
            font=FONT_H1,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        self.lbl_value.grid(row=1, column=0, sticky="sw", pady=(SPACE_SM, 0))

    def update_value(self, new_value):
        self.lbl_value.configure(text=str(new_value))


class EffectCard(ctk.CTkButton):
    def __init__(self, parent, text, icon="", command=None, **kwargs):
        display_text = f"{icon} {text}" if icon else text
        
        super().__init__(
            parent, 
            text=display_text, 
            command=self._on_click, 
            **kwargs
        )
        
        self.user_command = command
        self.is_active = False
        self.effect_name = text
        
        self.off_color = BG_ELEVATED
        self.on_color = ACCENT_PRIMARY
        self.hover_off = BG_HOVER
        self.hover_on = ACCENT_PRIMARY_HOVER
        self.border_off = BORDER_DEFAULT
        self.border_on = ACCENT_PRIMARY
        
        self.configure(
            fg_color=self.off_color,
            hover_color=self.hover_off,
            text_color=TEXT_SECONDARY,
            height=HEIGHT_BUTTON_LG,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=self.border_off,
            font=FONT_BODY,
            anchor="center"
        )

    def _on_click(self):
        self.is_active = not self.is_active
        
        if self.is_active:
            self.configure(
                fg_color=self.on_color,
                hover_color=self.hover_on,
                border_color=self.border_on,
                border_width=BORDER_WIDTH_MEDIUM,
                text_color=TEXT_PRIMARY
            )
        else:
            self.configure(
                fg_color=self.off_color,
                hover_color=self.hover_off,
                border_color=self.border_off,
                border_width=BORDER_WIDTH_MEDIUM,
                text_color=TEXT_SECONDARY
            )
        
        if self.user_command:
            self.user_command()

    def get(self):
        return 1 if self.is_active else 0


class SectionHeader(ctk.CTkFrame):
    def __init__(self, parent, title, description="", **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(
            self,
            text=title,
            font=FONT_H3,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        title_label.grid(row=0, column=0, sticky="w")
        
        if description:
            desc_label = ctk.CTkLabel(
                self,
                text=description,
                font=FONT_BODY_SMALL,
                text_color=TEXT_TERTIARY,
                anchor="w"
            )
            desc_label.grid(row=1, column=0, sticky="w", pady=(SPACE_XS, 0))


class StatusIndicator(ctk.CTkFrame):
    def __init__(self, parent, status="idle", **kwargs):
        super().__init__(
            parent,
            fg_color="transparent",
            **kwargs
        )
        
        self.status_colors = {
            "idle": STATUS_IDLE,
            "processing": STATUS_PROCESSING,
            "complete": STATUS_COMPLETE,
            "error": ACCENT_ERROR
        }
        
        self.status_icons = {
            "idle": "○",
            "processing": "◉",
            "complete": "●",
            "error": "✕"
        }
        
        self.status_texts = {
            "idle": "Ready",
            "processing": "Processing",
            "complete": "Complete",
            "error": "Error"
        }
        
        self.indicator = ctk.CTkLabel(
            self,
            text=self.status_icons[status],
            font=(FONT_FAMILY_FALLBACK, 14),
            text_color=self.status_colors[status],
            width=20
        )
        self.indicator.pack(side="left", padx=(0, SPACE_XS))
        
        self.status_label = ctk.CTkLabel(
            self,
            text=self.status_texts[status],
            font=FONT_BODY_SMALL,
            text_color=TEXT_SECONDARY
        )
        self.status_label.pack(side="left")
        
    def set_status(self, status):
        """Update status indicator"""
        if status in self.status_colors:
            self.indicator.configure(
                text=self.status_icons[status],
                text_color=self.status_colors[status]
            )
            self.status_label.configure(text=self.status_texts[status])