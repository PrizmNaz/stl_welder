import tkinter as tk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ----------------------------
# Класс для визуализации
# ----------------------------
class TrajectoryVisualizer:
    def __init__(self, parent_frame):
        self.figure, self.ax = plt.subplots()
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=1)
        self.ax.set_aspect('equal')
        self.ax.set_title("Визуализация траекторий")
        self.legend_added = False

    def clear(self):
        self.ax.clear()
        self.ax.set_aspect('equal')
        self.legend_added = False

    def plot_trajectory(self, points, segments, draw_direction=True):
        self.ax.plot(points[:, 0], points[:, 1], 'k-', alpha=0.3, label='Исходный контур')
        for seg in segments:
            if seg[0] == 'line':
                start, end = seg[1], seg[2]
                self.ax.plot([start[0], end[0]], [start[1], end[1]], 'r-', linewidth=2, label='Прямая')
                if draw_direction:
                    self.ax.annotate('', xy=(end[0], end[1]), xytext=(start[0], start[1]),
                                     arrowprops=dict(arrowstyle="->", color='r'))
            elif seg[0] == 'arc':
                start, mid, end = seg[1], seg[2], seg[3]
                self.ax.plot([start[0], mid[0], end[0]], [start[1], mid[1], end[1]], 'b--', linewidth=2, label='Дуга')
                if draw_direction:
                    self.ax.annotate('', xy=(mid[0], mid[1]), xytext=(start[0], start[1]),
                                     arrowprops=dict(arrowstyle="->", color='b'))

    def update(self, trajectories, traj_paths, exclude_set):
        self.clear()
        for t_idx, segments in enumerate(trajectories):
            points = traj_paths[t_idx]
            filtered_segs = [seg for seg_idx, seg in enumerate(segments)
                             if (t_idx, seg_idx) not in exclude_set]
            self.plot_trajectory(points, filtered_segs)
        if not self.legend_added:
            self.ax.legend()
            self.legend_added = True
        # Поворот отображения на 180° (инверсия осей)
        #self.ax.invert_xaxis()
        self.ax.invert_yaxis()
        self.canvas.draw()