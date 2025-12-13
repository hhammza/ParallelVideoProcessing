import tkinter as tk
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
from ui.styles import *

class RealTimeGraph(ctk.CTkFrame):
    def __init__(self, parent, title="Performance", **kwargs):
        super().__init__(
            parent, 
            fg_color=BG_ELEVATED,
            corner_radius=RADIUS_LG,
            border_width=BORDER_WIDTH_MEDIUM,
            border_color=BORDER_SUCCESS,
            **kwargs
        )
        
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=SPACE_MD, pady=(SPACE_MD, SPACE_SM))
        
        title_label = ctk.CTkLabel(
            header, 
            text=title, 
            font=FONT_H4,
            text_color=TEXT_PRIMARY,
            anchor="w"
        )
        title_label.pack(side="left")
        
        graph_container = ctk.CTkFrame(
            self,
            fg_color=BG_PRIMARY,
            corner_radius=RADIUS_MD,
            border_width=BORDER_WIDTH_THIN,
            border_color=BORDER_DEFAULT
        )
        graph_container.pack(fill="both", expand=True, padx=SPACE_MD, pady=(0, SPACE_MD))
        
        self.fig = Figure(figsize=(6, 2.5), dpi=100)
        self.fig.patch.set_facecolor(BG_PRIMARY)
        self.fig.subplots_adjust(left=0.1, right=0.95, bottom=0.2, top=0.9)
        
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(BG_PRIMARY)
        
        self.ax.tick_params(colors=TEXT_TERTIARY, labelsize=8)
        self.ax.spines['bottom'].set_color(BORDER_SUBTLE)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['left'].set_color(BORDER_SUBTLE)
        self.ax.spines['right'].set_visible(False)
        
        self.line, = self.ax.plot([], [], color=ACCENT_SUCCESS, linewidth=2.5, marker='o', markersize=4, markerfacecolor=ACCENT_PRIMARY, markeredgewidth=0)
        self.ax.grid(True, color=BORDER_SUBTLE, linestyle=':', linewidth=0.5, alpha=0.5)
        
        self.ax.set_xlabel('Time', color=TEXT_SECONDARY, fontsize=9)
        self.ax.set_ylabel('FPS', color=TEXT_SECONDARY, fontsize=9)
        
        self.x_data = []
        self.y_data = []
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=SPACE_SM, pady=SPACE_SM)
        
    def update_graph(self, x_val, y_val):
        """Update graph with new data point"""
        self.x_data.append(x_val)
        self.y_data.append(y_val)
        
        max_points = 50
        if len(self.y_data) > max_points:
            self.x_data = self.x_data[-max_points:]
            self.y_data = self.y_data[-max_points:]
        
        self.line.set_data(range(len(self.y_data)), self.y_data)
        
        self.ax.set_xlim(0, max(10, len(self.y_data)))
        current_max = max(self.y_data) if self.y_data else 10
        self.ax.set_ylim(0, max(10, current_max * 1.2))
        
        self.canvas.draw()
        
    def reset(self):
        
        self.x_data = []
        self.y_data = []
        self.line.set_data([], [])
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.canvas.draw()