import numpy as np
from svgpathtools import svg2paths
from utils import get_angle_sequence, analyze_turns
from settings import Config

# ----------------------------
# Класс для обработки SVG
# ----------------------------
class SvgProcessor:
    def __init__(self, filename="test-1.svg"):
        self.filename = filename
        self.trajectories = []
        self.traj_paths = []

    @staticmethod
    def compute_angle(p1: list, p2: list) -> float:
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        angle_rad = np.arctan2(dy, dx)
        angle_deg = np.degrees(angle_rad)
        return angle_deg

    @staticmethod
    def extract_paths_from_svg(filename: str) -> list:
        paths, _ = svg2paths(filename)
        return paths

    @staticmethod
    def sample_path(path, num_points=1000) -> np.array:
        t_values = np.linspace(0, 1, num_points)
        points = [path.point(t) for t in t_values]
        return np.array([[pt.real, pt.imag] for pt in points])

    @staticmethod
    def fit_line(points) -> float:
        start, end = points[0], points[-1]
        line_vec = end - start
        norm = np.linalg.norm(line_vec)
        if norm == 0:
            return 0.0
        dir_vec = line_vec / norm
        distances = np.abs(np.cross(points - start, dir_vec))
        return np.max(distances)

    @staticmethod
    def fit_circle(points):
        x = points[:, 0]
        y = points[:, 1]
        A_mat = np.column_stack((2 * x, 2 * y, np.ones(len(points))))
        b = x**2 + y**2
        sol, _, _, _ = np.linalg.lstsq(A_mat, b, rcond=None)
        cx, cy, c = sol
        radius = np.sqrt(cx**2 + cy**2 + c)
        distances = np.sqrt((x - cx)**2 + (y - cy)**2)
        error = np.max(np.abs(distances - radius))
        return cx, cy, radius, error

    @staticmethod
    def segment_contour(points, tol_line=0.1, tol_circle=0.1) -> list:
        segments = []

        def recursive_segment(start_idx, end_idx):
            seg_points = points[start_idx:end_idx + 1]
            if len(seg_points) < 2:
                return

            error_line = SvgProcessor.fit_line(seg_points)
            if error_line < tol_line:
                #a0 = SvgProcessor.compute_angle(seg_points[0], seg_points[1]) + Config.ANGLE_MODIFIER
                #a1 = SvgProcessor.compute_angle(seg_points[-2], seg_points[-1]) + Config.ANGLE_MODIFIER
                po0 = np.append(seg_points[0], [Config.Z, Config.O, Config.A, 0])
                po1 = np.append(seg_points[-1], [Config.Z, Config.O, Config.A, 0])
                segments.append(('line', po0, po1))
                return

            cx, cy, radius, error_circle = SvgProcessor.fit_circle(seg_points)
            if error_circle < tol_circle:
                mid_idx = (start_idx + end_idx) // 2
                #a0 = SvgProcessor.compute_angle(seg_points[0], seg_points[1]) + Config.ANGLE_MODIFIER
                #a1 = SvgProcessor.compute_angle(points[mid_idx - 1], points[mid_idx]) + Config.ANGLE_MODIFIER
                #a2 = SvgProcessor.compute_angle(seg_points[-2], seg_points[-1]) + Config.ANGLE_MODIFIER
                po0 = np.append(seg_points[0], [Config.Z, Config.O, Config.A, 0])
                po1 = np.append(points[mid_idx], [Config.Z, Config.O, Config.A, 0])
                po2 = np.append(seg_points[-1], [Config.Z, Config.O, Config.A, 0])
                segments.append(('arc', po0, po1, po2))
                return

            mid = (start_idx + end_idx) // 2
            recursive_segment(start_idx, mid)
            recursive_segment(mid, end_idx)

        recursive_segment(0, len(points) - 1)
        return segments

    def process(self, tol_line: float, tol_circle: float):
        paths = self.extract_paths_from_svg(self.filename)
        trajectories = []
        traj_paths = []
        for path in paths:
            pts = self.sample_path(path)
            mid = len(pts) // 2
            segs = (
                self.segment_contour(pts[:mid], tol_line, tol_circle) +
                self.segment_contour(pts[mid:], tol_line, tol_circle)
            )
            trajectories.append(segs)
            traj_paths.append(pts)
        self.trajectories = trajectories
        self.traj_paths = traj_paths
        return trajectories, traj_paths

    def generate_commands(self, trajectories, exclude_set=None) -> str:
        if exclude_set is None:
            exclude_set = set()
        commands = []
        xmax = 0
        # Вычисляем xmax по включённым сегментам
        for tr_idx, segs in enumerate(trajectories):
            for seg_idx, seg in enumerate(segs):
                if (tr_idx, seg_idx) in exclude_set:
                    continue
                if seg[0] == 'line':
                    xmax = max(xmax, seg[1][0], seg[2][0])
                elif seg[0] == 'arc':
                    xmax = max(xmax, seg[1][0], seg[2][0], seg[3][0])
        # Генерируем команды для каждой траектории
        for idx, segs in enumerate(trajectories):
            filtered_segs = [seg for seg_idx, seg in enumerate(segs)
                             if (idx, seg_idx) not in exclude_set]
            if not filtered_segs:
                continue
            angle_seq = get_angle_sequence(filtered_segs)
            max_pos, max_neg, overall = analyze_turns(angle_seq)
            #commands.append(f"Траектория {idx+1}:")
            #commands.append(f"  Максимальный поворот в положительную сторону: {max_pos:.2f}°")
            #commands.append(f"  Максимальный поворот в отрицательную сторону: {max_neg:.2f}°")
            #commands.append(f"  Общий поворот: {overall:.2f}°\n")
            start = filtered_segs[0][1]
            #commands.append(f"LAPPRO TRANS({(xmax - start[0]) * Config.SCALER}, {start[1] * Config.SCALER},"
            #                f"{start[2]},{start[3]},{start[4]},{start[5]}), 50")
            #commands.append("HERE #ref")
            #commands.append("DECOMPOSE x[0] = #ref")
            #if idx % 2 != 0:
            #    shift = 360 - max_pos
            #    commands.append(f"IF x[5] >= {shift} THEN")
            #    commands.append("SPEED 2000 mm/s")
            #    commands.append("DRIVE 6, -360")
            #else:
            #    shift = -360 - max_neg
            #    commands.append(f"IF x[5] <= {shift} THEN")
            #    commands.append("SPEED 2000 mm/s")
            #    commands.append("DRIVE 6, 360")
            #commands.append("END")
            commands.append("SIGNAL prep_emitting")
            commands.append(f"LMOVE TRANS({(xmax - start[0]) * Config.SCALER}, {start[1] * Config.SCALER},"
                            f"{start[2]},{start[3]},{start[4]},{start[5]})")
            commands.append("SIGNAL start_emitting")
            commands.append("SWAIT emittion_status")
            commands.append("LWS HERE, 1")
            for seg in filtered_segs:
                if seg[0] == 'line':
                    commands.append(f"LWC TRANS({(xmax - seg[1][0]) * Config.SCALER}, {seg[1][1] * Config.SCALER},"
                                    f"{seg[1][2]},{seg[1][3]},{seg[1][4]},{seg[1][5]}), 1")
                    commands.append(f"LWC TRANS({(xmax - seg[2][0]) * Config.SCALER}, {seg[2][1] * Config.SCALER},"
                                    f"{seg[2][2]},{seg[2][3]},{seg[2][4]},{seg[2][5]}), 1")
                elif seg[0] == 'arc':
                    commands.append(f"LWC TRANS({(xmax - seg[1][0]) * Config.SCALER}, {seg[1][1] * Config.SCALER},"
                                    f"{seg[1][2]},{seg[1][3]},{seg[1][4]},{seg[1][5]}), 1")
                    commands.append(f"C1WC TRANS({(xmax - seg[2][0]) * Config.SCALER}, {seg[2][1] * Config.SCALER},"
                                    f"{seg[2][2]},{seg[2][3]},{seg[2][4]},{seg[2][5]}), 1")
                    commands.append(f"C2WC TRANS({(xmax - seg[3][0]) * Config.SCALER}, {seg[3][1] * Config.SCALER},"
                                    f"{seg[3][2]},{seg[3][3]},{seg[3][4]},{seg[3][5]}), 1")
            
            commands.append(f"LWE TRANS({(xmax - seg[-1][0]) * Config.SCALER}, {seg[-1][1] * Config.SCALER},"
                                    f"{seg[-1][2]},{seg[-1][3]},{seg[-1][4]},{seg[-1][5]})")
            commands.append("break")
            commands.append("SIGNAL stop_emitting")
            commands.append("SWAIT -emittion_status")
            #commands.append("LDEPART 50\n")
        return "\n".join(commands)