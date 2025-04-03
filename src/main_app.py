from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QDoubleSpinBox, QFileDialog, QMessageBox,
    QCheckBox, QScrollArea, QFrame
)

from svg_processor import SvgProcessor
from plotter import TrajectoryVisualizer
from qt_profile import dark_style

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SVG Trajectory Processor")
        self.processor = SvgProcessor()
        self.tol_line = 0.1
        self.tol_circle = 0.1
        self.exclude_vars = {}  # ключ: (т_idx, с_idx) -> QCheckBox

        # Основной виджет и layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Левая панель управления
        control_widget = QWidget()
        control_layout = QVBoxLayout(control_widget)
        control_widget.setFixedWidth(300)

        # Кнопка "Открыть SVG файл"
        open_button = QPushButton("Открыть SVG файл")
        open_button.clicked.connect(self.open_file)
        control_layout.addWidget(open_button)

        # tol_line
        control_layout.addWidget(QLabel("tol_line:"))
        self.tol_line_spin = QDoubleSpinBox()
        self.tol_line_spin.setValue(self.tol_line)
        self.tol_line_spin.setSingleStep(0.1)
        control_layout.addWidget(self.tol_line_spin)

        # tol_circle
        control_layout.addWidget(QLabel("tol_circle:"))
        self.tol_circle_spin = QDoubleSpinBox()
        self.tol_circle_spin.setValue(self.tol_circle)
        self.tol_circle_spin.setSingleStep(0.1)
        control_layout.addWidget(self.tol_circle_spin)

        # Кнопка "Пересчитать"
        recalc_button = QPushButton("Пересчитать")
        recalc_button.clicked.connect(self.process_and_update)
        control_layout.addWidget(recalc_button)

        # Кнопка "Сохранить результаты"
        save_button = QPushButton("Сохранить результаты")
        save_button.clicked.connect(self.save_results)
        control_layout.addWidget(save_button)

        # Панель для исключения сегментов с прокруткой
        self.exclude_frame = QFrame()
        self.exclude_frame.setFrameStyle(QFrame.StyledPanel)
        exclude_layout = QVBoxLayout(self.exclude_frame)
        exclude_layout.addWidget(QLabel("Исключить сегменты"))

        self.exclude_scroll = QScrollArea()
        self.exclude_scroll.setWidgetResizable(True)
        self.exclude_inner = QWidget()
        self.exclude_inner_layout = QVBoxLayout(self.exclude_inner)
        self.exclude_scroll.setWidget(self.exclude_inner)
        exclude_layout.addWidget(self.exclude_scroll)
        control_layout.addWidget(self.exclude_frame)

        main_layout.addWidget(control_widget)

        # Правая панель для визуализации
        vis_widget = QWidget()
        vis_layout = QVBoxLayout(vis_widget)
        self.visualizer = TrajectoryVisualizer()
        vis_layout.addWidget(self.visualizer.get_canvas())
        main_layout.addWidget(vis_widget)

        self.setStyleSheet(dark_style)
        self.process_and_update()

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Открыть SVG файл", "", "SVG files (*.svg)")
        if file_path:
            self.processor.filename = file_path
            self.process_and_update()

    def get_exclude_set(self):
        # Возвращает множество индексов сегментов, которые не выбраны (т.е. исключены)
        exclude_set = set()
        for key, checkbox in self.exclude_vars.items():
            if not checkbox.isChecked():
                exclude_set.add(key)
        return exclude_set

    def process_and_update(self):
        self.tol_line = self.tol_line_spin.value()
        self.tol_circle = self.tol_circle_spin.value()
        self.trajectories, self.traj_paths = self.processor.process(self.tol_line, self.tol_circle)

        # Обновляем панель для исключения сегментов:
        # Очищаем предыдущие виджеты
        for i in reversed(range(self.exclude_inner_layout.count())):
            widget = self.exclude_inner_layout.takeAt(i).widget()
            if widget is not None:
                widget.deleteLater()
        self.exclude_vars.clear()

        # Добавляем новые чекбоксы для каждого сегмента
        for t_idx, segments in enumerate(self.trajectories):
            for s_idx, seg in enumerate(segments):
                checkbox = QCheckBox(f"Траектория {t_idx+1}, Сегмент {s_idx+1} ({seg[0]})")
                checkbox.setChecked(True)
                checkbox.stateChanged.connect(self.update_excludes)
                self.exclude_inner_layout.addWidget(checkbox)
                self.exclude_vars[(t_idx, s_idx)] = checkbox

        self.update_excludes()

    def update_excludes(self):
        exclude_set = self.get_exclude_set()
        self.visualizer.update(self.trajectories, self.traj_paths, exclude_set)

    def save_results(self):
        exclude_set = self.get_exclude_set()
        commands = self.processor.generate_commands(self.trajectories, exclude_set)
        file_path, _ = QFileDialog.getSaveFileName(self, "Сохранить результаты", "", "Text files (*.txt)")
        if file_path:
            with open(file_path, "w") as f:
                f.write(commands)
            QMessageBox.information(self, "Сохранено", f"Результаты сохранены в {file_path}")


