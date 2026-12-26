"""Modern PySide6 interface for the Sudoku CSP solver."""
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QIntValidator, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QComboBox,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFrame, QTabWidget, QSlider,
    QCheckBox, QFileDialog, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QProgressBar, QSizePolicy, QAbstractItemView
)

import benchmark
from csp import PEERS, conflicts, parse
from puzzles import PUZZLES
from solvers import ALGORITHMS, solve


LIGHT_QSS = """
QMainWindow, QWidget {
    background: #f4f6fa; color: #202b3c;
    font-family: "Segoe UI"; font-size: 10pt;
}
QFrame#Card { background: #ffffff; border: 1px solid #e1e6ef; border-radius: 14px; }
QLabel#Title { font-size: 22pt; font-weight: 700; color: #17243a; }
QLabel#Subtitle, QLabel#Muted { color: #6b778c; }
QLabel#Section { font-size: 12pt; font-weight: 700; color: #263b5b; padding-bottom: 3px; }
QPushButton {
    background: #edf1f7; color: #26364d; border: 1px solid #d9e0eb;
    border-radius: 8px; padding: 6px 10px; min-height: 22px; font-weight: 600;
}
QPushButton:hover { background: #e2e9f4; border-color: #9aaed0; }
QPushButton:pressed { background: #d5dfef; }
QPushButton#Primary { background: #315fba; color: #ffffff; border: 1px solid #315fba; }
QPushButton#Primary:hover { background: #274f9f; }
QPushButton#Accent { background: #e8effc; color: #284f98; border: 1px solid #cbd9f5; }
QComboBox {
    background: #ffffff; color: #202b3c; border: 1px solid #d5deea;
    border-radius: 8px; padding: 6px 9px; min-height: 24px;
}
QComboBox:focus { border: 1px solid #4777cb; }
QTabWidget::pane { border: 1px solid #e1e6ef; border-radius: 12px; background: #f4f6fa; top: -1px; }
QTabBar::tab { background: #e9edf4; color: #52627a; padding: 10px 17px; margin-right: 4px; border-top-left-radius: 8px; border-top-right-radius: 8px; font-weight: 600; }
QTabBar::tab:selected { background: #315fba; color: white; }
QTabBar::tab:hover:!selected { background: #dde5f2; }
QSlider::groove:horizontal { height: 5px; background: #dce3ed; border-radius: 2px; }
QSlider::handle:horizontal { background: #315fba; width: 16px; margin: -5px 0; border-radius: 8px; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 16px; height: 16px; }
QTableWidget { background: #ffffff; color: #202b3c; border: 1px solid #e1e6ef; border-radius: 8px; gridline-color: #e7ebf2; selection-background-color: #dce8fb; selection-color: #202b3c; }
QHeaderView::section { background: #edf1f7; color: #344660; padding: 8px; border: none; font-weight: 700; }
QProgressBar { background: #e5eaf2; border: none; border-radius: 5px; height: 9px; }
QProgressBar::chunk { background: #4777cb; border-radius: 5px; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 3px; }
QScrollBar::handle:vertical { background: #c5cfde; border-radius: 5px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""

DARK_QSS = """
QMainWindow, QWidget { background: #111827; color: #e6edf7; font-family: "Segoe UI"; font-size: 10pt; }
QFrame#Card { background: #1b2638; border: 1px solid #2c3a50; border-radius: 14px; }
QLabel#Title { font-size: 22pt; font-weight: 700; color: #f1f5fb; }
QLabel#Subtitle, QLabel#Muted { color: #a5b2c5; }
QLabel#Section { font-size: 12pt; font-weight: 700; color: #dbe7fb; padding-bottom: 3px; }
QPushButton { background: #29364b; color: #e5edf7; border: 1px solid #3a4a63; border-radius: 8px; padding: 6px 10px; min-height: 22px; font-weight: 600; }
QPushButton:hover { background: #354762; border-color: #6b8fc9; }
QPushButton:pressed { background: #405575; }
QPushButton#Primary { background: #4777cb; color: white; border: 1px solid #4777cb; }
QPushButton#Primary:hover { background: #5887d8; }
QPushButton#Accent { background: #263b5b; color: #d9e6ff; border: 1px solid #3c5680; }
QComboBox { background: #202d41; color: #e6edf7; border: 1px solid #3a4a63; border-radius: 8px; padding: 6px 9px; min-height: 24px; }
QComboBox:focus { border: 1px solid #6b94df; }
QComboBox QAbstractItemView { background: #202d41; color: #e6edf7; selection-background-color: #35588f; }
QTabWidget::pane { border: 1px solid #2c3a50; border-radius: 12px; background: #111827; top: -1px; }
QTabBar::tab { background: #202d41; color: #b8c5d8; padding: 10px 17px; margin-right: 4px; border-top-left-radius: 8px; border-top-right-radius: 8px; font-weight: 600; }
QTabBar::tab:selected { background: #4777cb; color: white; }
QTabBar::tab:hover:!selected { background: #2a3b54; }
QSlider::groove:horizontal { height: 5px; background: #35445a; border-radius: 2px; }
QSlider::handle:horizontal { background: #79a3f0; width: 16px; margin: -5px 0; border-radius: 8px; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 16px; height: 16px; }
QTableWidget { background: #1b2638; color: #e6edf7; border: 1px solid #2c3a50; border-radius: 8px; gridline-color: #2c3a50; selection-background-color: #31496b; selection-color: #ffffff; }
QHeaderView::section { background: #26364c; color: #dce7f7; padding: 8px; border: none; font-weight: 700; }
QProgressBar { background: #29364b; border: none; border-radius: 5px; height: 9px; }
QProgressBar::chunk { background: #6b94df; border-radius: 5px; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 3px; }
QScrollBar::handle:vertical { background: #465873; border-radius: 5px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""


class SolverWorker(QThread):
    finished_result = Signal(object)
    failed = Signal(str)

    def __init__(self, puzzle, algorithm, record_trace=False):
        super().__init__()
        self.puzzle = puzzle[:]
        self.algorithm = algorithm
        self.record_trace = record_trace

    def run(self):
        try:
            result = solve(self.puzzle, self.algorithm)
            if self.record_trace and result.solution:
                result.trace = solve(self.puzzle, self.algorithm, record=True).trace
            self.finished_result.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))


class BenchmarkWorker(QThread):
    finished_rows = Signal(object)
    failed = Signal(str)

    def run(self):
        try:
            self.finished_rows.emit(benchmark.run())
        except Exception as exc:
            self.failed.emit(str(exc))


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Sudoku and Intelligent Puzzle Solver')
        self.resize(1360, 860)
        self.setMinimumSize(1120, 720)
        self.dark_mode = False
        self.algorithm = 'Combined'
        self.level = 'Easy'
        self.speed = 65
        self.animate = True
        self.index = {level: 0 for level in PUZZLES}
        self.selected = 0
        self.busy = False
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animation_tick)
        self.trace = []
        self.trace_pos = 0
        self.result = None
        self.worker = None
        self.benchmark_worker = None
        self._build_ui()
        self.apply_theme()
        self.load_preset()
        QShortcut(QKeySequence('Ctrl+Return'), self, activated=self.on_solve)

    def _build_ui(self):
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel('Sudoku and Intelligent Puzzle Solver')
        title.setObjectName('Title')
        subtitle = QLabel('A Constraint Satisfaction approach')
        subtitle.setObjectName('Subtitle')
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()
        self.theme_button = QPushButton('Switch to dark mode')
        self.theme_button.clicked.connect(self.toggle_theme)
        header.addWidget(self.theme_button)
        root.addLayout(header)

        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._build_solver_tab(), 'Puzzle Solver')
        self.tabs.addTab(self._build_lab_tab(), 'Algorithm Lab')
        self.tabs.addTab(self._build_comparison_tab(), 'Performance Comparison')
        self.tabs.addTab(self._build_about_tab(), 'About')
        self.setCentralWidget(central)

    def card(self, layout=None):
        frame = QFrame()
        frame.setObjectName('Card')
        if layout is None:
            layout = QVBoxLayout(frame)
        else:
            frame.setLayout(layout)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        return frame

    def heading(self, text):
        label = QLabel(text)
        label.setObjectName('Section')
        return label

    def _build_solver_tab(self):
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(10)
        top = QHBoxLayout()
        top.setSpacing(12)

        settings_layout = QVBoxLayout()
        settings_layout.setSpacing(6)
        settings_layout.addWidget(self.heading('Puzzle settings'))
        settings_layout.addWidget(QLabel('Difficulty'))
        self.level_box = QComboBox()
        self.level_box.addItems(list(PUZZLES))
        self.level_box.currentTextChanged.connect(self.change_level)
        settings_layout.addWidget(self.level_box)
        settings_layout.addWidget(QLabel('Algorithm'))
        self.algorithm_box = QComboBox()
        self.algorithm_box.addItems(list(ALGORITHMS))
        self.algorithm_box.setCurrentText('Combined')
        self.algorithm_box.currentTextChanged.connect(self.change_algorithm)
        settings_layout.addWidget(self.algorithm_box)
        self.btn_load = QPushButton('Load puzzle from file…')
        self.btn_load.clicked.connect(self.open_file)
        settings_layout.addWidget(self.btn_load)
        self.btn_solve = QPushButton('Solve')
        self.btn_solve.setObjectName('Primary')
        self.btn_solve.clicked.connect(self.on_solve)
        settings_layout.addWidget(self.btn_solve)
        self.btn_step = QPushButton('Step')
        self.btn_step.clicked.connect(self.on_step)
        settings_layout.addWidget(self.btn_step)
        self.btn_stop = QPushButton('Stop animation')
        self.btn_stop.clicked.connect(self.stop_animation)
        settings_layout.addWidget(self.btn_stop)
        row = QHBoxLayout()
        self.btn_reset = QPushButton('Reset')
        self.btn_reset.clicked.connect(self.reset)
        self.btn_clear = QPushButton('Clear')
        self.btn_clear.clicked.connect(self.clear)
        row.addWidget(self.btn_reset)
        row.addWidget(self.btn_clear)
        settings_layout.addLayout(row)
        self.btn_next = QPushButton('Next preset puzzle')
        self.btn_next.clicked.connect(self.next_puzzle)
        settings_layout.addWidget(self.btn_next)
        settings_layout.addSpacing(4)
        settings_layout.addWidget(QLabel('Animation speed'))
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(1, 100)
        self.speed_slider.setValue(self.speed)
        self.speed_slider.valueChanged.connect(self.change_speed)
        settings_layout.addWidget(self.speed_slider)
        self.animate_box = QCheckBox('Animate solving steps')
        self.animate_box.setChecked(True)
        self.animate_box.toggled.connect(self.change_animation)
        settings_layout.addWidget(self.animate_box)
        settings_layout.addStretch()
        settings_card = self.card(settings_layout)
        settings_card.setMinimumWidth(235)
        settings_card.setMaximumWidth(285)
        settings_card.layout().setContentsMargins(13, 11, 13, 11)
        settings_card.layout().setSpacing(6)
        top.addWidget(settings_card)

        grid_layout = QVBoxLayout()
        grid_layout.addWidget(self.heading('Sudoku board'))
        grid_layout.setSpacing(10)
        self.cell_widgets = []
        grid = QGridLayout()
        grid.setSpacing(0)
        grid.setContentsMargins(0, 0, 0, 0)
        for i in range(81):
            r, c = divmod(i, 9)
            cell = QPushButton('')
            cell.setFixedSize(45, 45)
            cell.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            cell.clicked.connect(lambda checked=False, n=i: self.select_cell(n))
            cell.setProperty('cell_index', i)
            self.cell_widgets.append(cell)
            grid.addWidget(cell, r, c)
        grid_card = self.card(grid_layout)
        grid_layout.addLayout(grid)
        grid_layout.addWidget(QLabel('Select a cell, then type 1–9. Press Delete to clear it.'))
        top.addWidget(grid_card, 1)

        stats_layout = QVBoxLayout()
        stats_layout.addWidget(self.heading('Solver statistics'))
        self.status_label = QLabel('Ready to solve')
        self.status_label.setWordWrap(True)
        self.status_label.setMinimumHeight(48)
        stats_layout.addWidget(self.status_label)
        self.time_value = self.stat_value('Execution time', '—')
        stats_layout.addWidget(self.time_value[0])
        self.nodes_value = self.stat_value('Nodes expanded', '—')[0]
        stats_layout.addWidget(self.nodes_value)
        self.backtracks_value = self.stat_value('Backtracks', '—')[0]
        stats_layout.addWidget(self.backtracks_value)
        stats_layout.addStretch()
        self.compare_button = QPushButton('Compare all algorithms')
        self.compare_button.setObjectName('Accent')
        self.compare_button.clicked.connect(self.compare)
        stats_layout.addWidget(self.compare_button)
        stats_card = self.card(stats_layout)
        stats_card.setMinimumWidth(215)
        stats_card.setMaximumWidth(270)
        top.addWidget(stats_card)

        outer.addLayout(top, 1)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        outer.addWidget(self.progress)
        return page

    def stat_value(self, label, value):
        box = QFrame()
        box.setObjectName('Card')
        lay = QVBoxLayout(box)
        lay.setContentsMargins(10, 8, 10, 8)
        name = QLabel(label)
        name.setObjectName('Muted')
        val = QLabel(value)
        val.setStyleSheet('font-size: 16pt; font-weight: 700;')
        lay.addWidget(name)
        lay.addWidget(val)
        box.value_label = val
        return box, val

    def _build_lab_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(14)
        layout.addWidget(self.heading('Algorithm Lab'))
        intro = QLabel('Choose an algorithm on the Puzzle Solver tab and run it to observe how search and constraint propagation affect the solution process.')
        intro.setWordWrap(True)
        layout.addWidget(intro)
        descriptions = [
            ('Backtracking', 'Baseline search: tries legal values and undoes assignments when a conflict is reached.'),
            ('Forward checking', 'Prunes a chosen digit from the domains of neighboring cells and detects empty domains early.'),
            ('MRV + LCV', 'Chooses the cell with the fewest legal values and tries values that restrict peers least.'),
            ('AC-3 (MAC)', 'Propagates constraints through neighboring cells to remove unsupported domain values.'),
            ('Combined', 'Combines forward checking, MRV/LCV and AC-3 to reduce unnecessary search.'),
        ]
        for name, description in descriptions:
            layout.addWidget(self.info_card(name, description))
        layout.addStretch()
        return page

    def info_card(self, title, description):
        lay = QVBoxLayout()
        lay.addWidget(self.heading(title))
        text = QLabel(description)
        text.setWordWrap(True)
        lay.addWidget(text)
        return self.card(lay)

    def _build_comparison_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        bar = QHBoxLayout()
        bar.addWidget(self.heading('Performance comparison'))
        bar.addStretch()
        self.run_benchmark_button = QPushButton('Run comparison')
        self.run_benchmark_button.setObjectName('Primary')
        self.run_benchmark_button.clicked.connect(self.compare)
        bar.addWidget(self.run_benchmark_button)
        self.export_button = QPushButton('Export CSV')
        self.export_button.clicked.connect(self.export_csv)
        bar.addWidget(self.export_button)
        layout.addLayout(bar)
        self.comparison_table = QTableWidget(0, len(benchmark.COLUMNS))
        self.comparison_table.setHorizontalHeaderLabels(benchmark.COLUMNS)
        self.comparison_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.comparison_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.comparison_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.comparison_table.setMinimumHeight(260)
        layout.addWidget(self.comparison_table)
        self.chart_placeholder = QLabel('Run comparison to generate benchmark results and charts.')
        self.chart_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_placeholder.setMinimumHeight(220)
        layout.addWidget(self.chart_placeholder, 1)
        self.comparison_rows = []
        return page

    def _build_about_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(14)
        layout.addWidget(self.heading('About this project'))
        layout.addWidget(QLabel('An Artificial Intelligence semester project that models Sudoku as a Constraint Satisfaction Problem (CSP).'))
        layout.addWidget(self.info_card('Project objectives', 'Solve Sudoku using several search and inference strategies, then compare their execution time, nodes expanded, backtracks and success.'))
        layout.addWidget(self.info_card('Technologies', 'Python, PySide6 / Qt for the desktop interface, and Matplotlib for benchmark charts.'))
        layout.addWidget(self.info_card('Puzzle input', 'Choose a built-in puzzle, load an 81-character text/CSV puzzle, or click cells and enter digits manually.'))
        layout.addStretch()
        return page

    def apply_theme(self):
        self.setStyleSheet(DARK_QSS if self.dark_mode else LIGHT_QSS)
        self.theme_button.setText('Switch to light mode' if self.dark_mode else 'Switch to dark mode')
        self.draw_board()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def set_status(self, text, result=None):
        self.status_label.setText(text)
        self.time_value[1].setText(f'{result.ms:.2f} ms' if result else '—')
        self.nodes_value.value_label.setText(str(result.nodes) if result else '—')
        self.backtracks_value.value_label.setText(str(result.backtracks) if result else '—')

    def load_preset(self):
        level = self.level
        n = self.index[level]
        self.set_puzzle(parse(PUZZLES[level][n]), f'{level} puzzle {n + 1} loaded.')

    def set_puzzle(self, puzzle, status):
        self.stop_animation()
        self.puzzle = puzzle[:]
        self.grid_values = puzzle[:]
        self.result = None
        self.trace = []
        self.trace_pos = 0
        self.set_status(status)
        self.draw_board()

    def draw_board(self):
        if not hasattr(self, 'cell_widgets') or not hasattr(self, 'grid_values'):
            return
        bad = conflicts(self.grid_values)
        for i, button in enumerate(self.cell_widgets):
            value = self.grid_values[i]
            given = bool(self.puzzle[i])
            selected = i == self.selected
            peer = i in PEERS[self.selected]
            if self.dark_mode:
                bg = '#263b55' if selected else '#202d41' if peer else '#1b2638'
                fg = '#ff8798' if i in bad else ('#f0f5fc' if given else '#91b7ff')
                strong = '#91a9ca'
                thin = '#3b4c63'
            else:
                bg = '#dce8fb' if selected else '#edf3fc' if peer else '#ffffff'
                fg = '#c9364d' if i in bad else ('#23334d' if given else '#315fba')
                strong = '#344c70'
                thin = '#d4ddea'
            border_left = f'3px solid {strong}' if i % 9 in (0, 3, 6) else f'1px solid {thin}'
            border_top = f'3px solid {strong}' if i // 9 in (0, 3, 6) else f'1px solid {thin}'
            border_right = f'3px solid {strong}' if i % 9 == 8 else f'1px solid {thin}'
            border_bottom = f'3px solid {strong}' if i // 9 == 8 else f'1px solid {thin}'
            button.setText(str(value) if value else '')
            button.setStyleSheet(f"QPushButton {{ background:{bg}; color:{fg}; border-left:{border_left}; border-top:{border_top}; border-right:{border_right}; border-bottom:{border_bottom}; border-radius:0px; font-size:17pt; font-weight:{'700' if given else '500'}; padding:0; }} QPushButton:hover {{ background:{'#354762' if self.dark_mode else '#e2e9f4'}; }}")

    def select_cell(self, index):
        self.selected = index
        self.draw_board()

    def keyPressEvent(self, event):
        key = event.key()
        if Qt.Key.Key_1 <= key <= Qt.Key.Key_9 and not self.busy:
            value = key - Qt.Key.Key_0
            self.grid_values[self.selected] = value
            self.puzzle[self.selected] = value
            self.set_status('Puzzle edited. Press Solve when ready.')
            self.draw_board()
        elif key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace) and not self.busy:
            self.grid_values[self.selected] = 0
            self.puzzle[self.selected] = 0
            self.set_status('Selected cell cleared.')
            self.draw_board()
        elif key == Qt.Key.Key_Left:
            self.selected = max(0, self.selected - 1); self.draw_board()
        elif key == Qt.Key.Key_Right:
            self.selected = min(80, self.selected + 1); self.draw_board()
        elif key == Qt.Key.Key_Up:
            self.selected = max(0, self.selected - 9); self.draw_board()
        elif key == Qt.Key.Key_Down:
            self.selected = min(80, self.selected + 9); self.draw_board()
        else:
            super().keyPressEvent(event)

    def change_level(self, level):
        self.level = level
        self.load_preset()

    def change_algorithm(self, algorithm):
        self.algorithm = algorithm
        self.set_status(f'Algorithm selected: {algorithm}.')

    def change_speed(self, value):
        self.speed = value

    def change_animation(self, checked):
        self.animate = checked

    def next_puzzle(self):
        if self.busy:
            return
        self.index[self.level] = (self.index[self.level] + 1) % len(PUZZLES[self.level])
        self.load_preset()

    def open_file(self):
        if self.busy:
            return
        path, _ = QFileDialog.getOpenFileName(self, 'Load Sudoku puzzle', '', 'Puzzle files (*.txt *.csv);;All files (*)')
        if not path:
            return
        try:
            self.set_puzzle(parse(Path(path).read_text(encoding='utf-8')), 'Puzzle loaded from file.')
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, 'Could not load puzzle', str(exc))

    def reset(self):
        if not self.busy:
            self.set_puzzle(self.puzzle, 'Puzzle reset to its starting state.')

    def clear(self):
        if not self.busy:
            self.set_puzzle([0] * 81, 'Grid cleared. Enter a puzzle manually.')

    def on_solve(self):
        if self.busy:
            return
        if self.animation_timer.isActive():
            self.finish_animation()
            return
        if conflicts(self.grid_values):
            self.set_status('Some digits repeat in a row, column or box. Correct the red cells first.')
            self.draw_board()
            return
        self.busy = True
        self.progress.show()
        self.set_status(f'Solving with {self.algorithm}…')
        self.worker = SolverWorker(self.grid_values, self.algorithm, self.animate)
        self.worker.finished_result.connect(self.solver_finished)
        self.worker.failed.connect(self.worker_failed)
        self.worker.start()

    def solver_finished(self, result):
        self.busy = False
        self.progress.hide()
        self.result = result
        self.trace = result.trace or []
        self.trace_pos = 0
        if not result.solution:
            self.set_status('No solution found.' if not result.timed_out else 'Solver reached its time limit.', result)
            return
        if self.animate and self.trace:
            self.set_status('Solution found. Playing solving steps…', result)
            self.animation_timer.start(max(15, 220 - self.speed * 2))
        else:
            self.grid_values = result.solution[:]
            self.set_status(f'Solved with {self.algorithm}.', result)
            self.draw_board()

    def animation_tick(self):
        if self.trace_pos >= len(self.trace):
            self.finish_animation()
            return
        cell, value = self.trace[self.trace_pos]
        self.grid_values[cell] = value
        self.selected = cell
        self.trace_pos += 1
        self.draw_board()

    def finish_animation(self):
        self.animation_timer.stop()
        if self.result and self.result.solution:
            self.grid_values = self.result.solution[:]
            self.set_status(f'Solved with {self.algorithm}.', self.result)
            self.draw_board()

    def stop_animation(self):
        if self.animation_timer.isActive():
            self.animation_timer.stop()
            self.set_status('Animation stopped. The current board is retained.', self.result)

    def on_step(self):
        if self.busy:
            return
        if not self.result or not self.trace:
            if not conflicts(self.grid_values):
                self.busy = True
                self.progress.show()
                self.set_status(f'Preparing steps with {self.algorithm}…')
                self.worker = SolverWorker(self.grid_values, self.algorithm, True)
                self.worker.finished_result.connect(self.step_ready)
                self.worker.failed.connect(self.worker_failed)
                self.worker.start()
            else:
                self.set_status('Correct the conflicting digits before solving.')
            return
        if self.trace_pos < len(self.trace):
            cell, value = self.trace[self.trace_pos]
            self.grid_values[cell] = value
            self.selected = cell
            self.trace_pos += 1
            self.draw_board()
        else:
            self.finish_animation()

    def step_ready(self, result):
        self.busy = False
        self.progress.hide()
        self.result = result
        self.trace = result.trace or []
        self.trace_pos = 0
        if result.solution and self.trace:
            self.set_status(f'Step 0 of {len(self.trace)}. Press Step to advance.', result)
        elif result.solution:
            self.grid_values = result.solution[:]
            self.set_status(f'Solved with {self.algorithm}.', result)
            self.draw_board()
        else:
            self.set_status('No solution found.', result)

    def worker_failed(self, message):
        self.busy = False
        self.progress.hide()
        QMessageBox.critical(self, 'Operation failed', message)
        self.set_status('An error occurred. See the message for details.')

    def compare(self):
        if self.busy:
            return
        self.busy = True
        self.progress.show()
        self.set_status('Running benchmarks for all algorithms and puzzle levels…')
        self.benchmark_worker = BenchmarkWorker()
        self.benchmark_worker.finished_rows.connect(self.benchmark_finished)
        self.benchmark_worker.failed.connect(self.worker_failed)
        self.benchmark_worker.start()

    def benchmark_finished(self, rows):
        self.busy = False
        self.progress.hide()
        self.comparison_rows = rows
        self.comparison_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.comparison_table.setItem(r, c, item)
        self.set_status('Benchmark comparison completed.')
        self.tabs.setCurrentIndex(2)
        self.draw_charts(rows)

    def draw_charts(self, rows):
        try:
            from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
            from matplotlib.figure import Figure
        except ImportError:
            self.chart_placeholder.setText('Charts require Matplotlib. Install it with: python -m pip install matplotlib')
            return
        if hasattr(self, 'chart_canvas'):
            self.chart_canvas.setParent(None)
            self.chart_canvas.deleteLater()
        if hasattr(self, 'chart_figure'):
            self.chart_figure.clear()
        self.chart_figure = Figure(figsize=(8, 3.0), tight_layout=True)
        ax = self.chart_figure.add_subplot(111)
        algorithms = list(ALGORITHMS)
        levels = list(PUZZLES)
        metric_col = 2
        width = 0.14
        for i, name in enumerate(algorithms):
            values = []
            for level in levels:
                match = next((row for row in rows if row[0] == level and row[1] == name), None)
                values.append(float(match[metric_col]) if match else 0)
            positions = [x + i * width for x in range(len(levels))]
            ax.bar(positions, values, width=width, label=name)
        ax.set_title('Average execution time by difficulty')
        ax.set_ylabel('Time (ms)')
        ax.set_xticks([x + width * (len(algorithms) - 1) / 2 for x in range(len(levels))], levels)
        ax.grid(axis='y', alpha=0.25)
        ax.set_axisbelow(True)
        ax.legend(fontsize=8, ncol=3)
        self.chart_canvas = FigureCanvasQTAgg(self.chart_figure)
        self.chart_placeholder.hide()
        self.tabs.widget(2).layout().addWidget(self.chart_canvas, 1)
        self.chart_canvas.draw()

    def export_csv(self):
        if not self.comparison_rows:
            QMessageBox.information(self, 'No results yet', 'Run a comparison before exporting results.')
            return
        path, _ = QFileDialog.getSaveFileName(self, 'Export benchmark results', 'sudoku_results.csv', 'CSV files (*.csv)')
        if path:
            try:
                benchmark.save_csv(self.comparison_rows, path)
                QMessageBox.information(self, 'Export complete', 'Benchmark results saved successfully.')
            except OSError as exc:
                QMessageBox.warning(self, 'Could not export', str(exc))


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = App()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
