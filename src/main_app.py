import tkinter as tk
from tkinter import filedialog, messagebox
from svg_processor import SvgProcessor
from plotter import TrajectoryVisualizer

# ----------------------------
# Основной класс приложения (UI)
# ----------------------------
class MainApp:
    def __init__(self, root):
        self.root = root
        root.title("SVG Trajectory Processor")
        self.processor = SvgProcessor("test-1.svg")
        self.tol_line = tk.DoubleVar(value=0.1)
        self.tol_circle = tk.DoubleVar(value=0.1)
        self.exclude_vars = {}  # ключ: (т_idx, с_idx) -> BooleanVar
        self.setup_controls()
        self.setup_visualization()
        self.process_and_update()

    def setup_controls(self):
        control_frame = tk.Frame(self.root)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        tk.Button(control_frame, text="Открыть SVG файл", command=self.open_file).pack(pady=5)

        tk.Label(control_frame, text="tol_line:").pack()
        tk.Entry(control_frame, textvariable=self.tol_line).pack()

        tk.Label(control_frame, text="tol_circle:").pack()
        tk.Entry(control_frame, textvariable=self.tol_circle).pack()

        tk.Button(control_frame, text="Пересчитать", command=self.process_and_update).pack(pady=5)
        tk.Button(control_frame, text="Сохранить результаты", command=self.save_results).pack(pady=5)

        self.exclude_frame = tk.LabelFrame(control_frame, text="Исключить сегменты")
        self.exclude_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.exclude_canvas = tk.Canvas(self.exclude_frame)
        self.exclude_scrollbar = tk.Scrollbar(self.exclude_frame, orient="vertical", command=self.exclude_canvas.yview)
        self.exclude_inner = tk.Frame(self.exclude_canvas)
        self.exclude_inner.bind(
            "<Configure>",
            lambda e: self.exclude_canvas.configure(scrollregion=self.exclude_canvas.bbox("all"))
        )
        self.exclude_canvas.create_window((0, 0), window=self.exclude_inner, anchor="nw")
        self.exclude_canvas.configure(yscrollcommand=self.exclude_scrollbar.set)
        self.exclude_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.exclude_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def open_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("SVG files", "*.svg")])
        if file_path:
            self.processor.filename = file_path
            self.process_and_update()

    def get_exclude_set(self):
        return {(t_idx, s_idx) for (t_idx, s_idx), var in self.exclude_vars.items() if not var.get()}

    def process_and_update(self):
        tol_line = self.tol_line.get()
        tol_circle = self.tol_circle.get()
        self.trajectories, self.traj_paths = self.processor.process(tol_line, tol_circle)

        # Обновляем панель для исключения сегментов
        self.exclude_vars.clear()
        for widget in self.exclude_inner.winfo_children():
            widget.destroy()
        for t_idx, segments in enumerate(self.trajectories):
            for s_idx, seg in enumerate(segments):
                var = tk.BooleanVar(value=True)
                self.exclude_vars[(t_idx, s_idx)] = var
                seg_type = seg[0]
                label = f"Траектория {t_idx+1}, Сегмент {s_idx+1} ({seg_type})"
                cb = tk.Checkbutton(self.exclude_inner, text=label, variable=var,
                                    command=self.update_excludes)
                cb.pack(anchor="w")
        self.update_excludes()

    def update_excludes(self):
        exclude_set = self.get_exclude_set()
        self.visualizer.update(self.trajectories, self.traj_paths, exclude_set)

    def save_results(self):
        exclude_set = self.get_exclude_set()
        commands = self.processor.generate_commands(self.trajectories, exclude_set)
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if file_path:
            with open(file_path, "w") as f:
                f.write(commands)
            messagebox.showinfo("Сохранено", f"Результаты сохранены в {file_path}")

    def setup_visualization(self):
        vis_frame = tk.Frame(self.root)
        vis_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.visualizer = TrajectoryVisualizer(vis_frame)