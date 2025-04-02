import pyqtgraph as pg
import numpy as np
from typing import List

# ----------------------------
# Класс для визуализации
# ----------------------------
class TrajectoryVisualizer:
    def __init__(self):
        self.canvas = pg.GraphicsLayoutWidget()
        self.plot = pg.PlotItem()
        self.legend = self.plot.addLegend()
        self.plot.setTitle("Визуализация траектории")
        self.plot.getViewBox().invertY(True)
        self.canvas.addItem(self.plot)

    def get_canvas(self) -> pg.GraphicsLayoutWidget:
        return self.canvas
    
    def _clear(self) -> None:
        self.plot.clear()

    def _plot_trajectory(self, points: np.ndarray, segments: List) -> None:
        self.plot.plot(points[:, 0], points[:, 1], pen='g', name='Исходная траектория')
        for seg in segments:
            if seg[0] == 'line':
                start, end = seg[1], seg[2]
                self.plot.plot([start[0], end[0]], [start[1], end[1]], pen='r', name='Прямая')

            elif seg[0] == 'arc':
                start, mid, end = seg[1], seg[2], seg[3]
                self.plot.plot([start[0], mid[0], end[0]], [start[1], mid[1], end[1]], pen='b', name='Дуга')

    def update(self, trajectories, traj_paths, exclude_set):
        self._clear()
        for t_idx, segments in enumerate(trajectories):
            points = traj_paths[t_idx]
            filtered_segs = [seg for seg_idx, seg in enumerate(segments)
                             if (t_idx, seg_idx) not in exclude_set]
            self._plot_trajectory(points, filtered_segs)
        # Поворот отображения на 180° (инверсия осей)
        # self.ax.invert_xaxis()
