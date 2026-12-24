import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib as mpl
import numpy as np
from PySide6 import QtCore, QtGui, QtWidgets as qt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from plot_sweep import PLOT_STYLE, SERIES, STYLE_DIR, draw_sweep, export_sweep

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parent / "results" / "xschem"
STEMS = ("gate-nmos", "gate-pmos")
TITLE = "TTIHP27a  |  MOS characterization"


def read_sweeps(folder):
    decks = [(folder / f"{stem}.spice").read_text() for stem in STEMS]
    nmos, pmos = [np.loadtxt(folder / f"{stem}.dat", ndmin=2) for stem in STEMS]
    # Columns are the positive sweep variable, signed G/D/B voltages, |ID|, gm and gm/|ID|.
    if nmos.shape != pmos.shape or not np.allclose(nmos[:, :3], pmos[:, :3] * [1, -1, -1], atol=1e-10, rtol=0):
        raise ValueError("The NMOS and PMOS sweeps use different bias points.")
    widths_um = []
    conditions = []
    for index, deck in enumerate(decks):
        name = ("N", "P")[index]
        device = re.search(rf"^X{name}\s+.*", deck, re.M).group()
        width, length = [float(re.search(rf"\b{key}=([\d.]+)u\b", device).group(1)) for key in ("w", "l")]
        widths_um.append(width)
        temp = re.search(r"^\.temp\s+(\S+)", deck, re.M).group(1)
        corner = re.search(r"^\.lib\s+\S+\s+(\S+)", deck, re.M).group(1)
        conditions.append(f"{corner}   ·   {temp} °C   ·   W/L = {width:g} µm / {length:g} µm")
    label = conditions[0] if conditions[0] == conditions[1] else f"N   {conditions[0]}     P   {conditions[1]}"
    sweeps = {}
    for bias in np.unique(nmos[:, 2]):
        mask = nmos[:, 2] == bias
        values = np.column_stack((nmos[mask, 0], nmos[mask, 4:], pmos[mask, 4:]))
        sweeps[bias] = values, nmos[mask, 1:4], pmos[mask, 1:4]
    return decks, widths_um, label, sweeps


def run_sweep():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT) as work:
        folder = Path(work)
        for stem in STEMS:
            messages = []
            commands = [
                ["xschem", "-x", "-s", "-n", "-q", "--netlist_path", folder, HERE / f"{stem}.sch"],
                ["ngspice", "-b", folder / f"{stem}.spice"],
            ]
            for command, directory in zip(commands, [HERE, folder]):
                run = subprocess.run(command, cwd=directory, text=True, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT)
                messages.append(f"{command[0]}  /  {stem}\n{run.stdout}\n")
                if run.returncode:
                    raise RuntimeError("".join(messages))
            (folder / f"{stem}.log").write_text("".join(messages))
        _, widths, label, sweeps = read_sweeps(folder)
        for bias, (values, n_nodes, p_nodes) in sweeps.items():
            conditions = (f"{label}   ·   |VDS| = {bias:.2f} V   ·   "
                          f"Bulk N/P = {n_nodes[0, 2]:g} / {p_nodes[0, 2]:g} V")
            export_sweep(folder / f"gate-sweep-{round(bias * 1000)}mv", values, widths, conditions)
        for result in sorted(folder.iterdir(), key=lambda path: path.suffix == ".dat"):
            result.replace(OUTPUT / result.name)


def show_schematic(stem):
    filename = f"{stem}.sch"
    if subprocess.run(["wmctrl", "-a", filename]).returncode:
        subprocess.Popen(["xschem", "-s", HERE / filename], cwd=HERE)


def make_table(columns):
    table = qt.QTableWidget(0, len(columns))
    table.setHorizontalHeaderLabels(columns)
    table.horizontalHeader().setSectionResizeMode(qt.QHeaderView.ResizeMode.Stretch)
    table.horizontalHeader().setDefaultAlignment(QtCore.Qt.AlignmentFlag.AlignVCenter | QtCore.Qt.AlignmentFlag.AlignLeft)
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(34)
    table.setEditTriggers(qt.QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(qt.QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(qt.QAbstractItemView.SelectionMode.SingleSelection)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    return table


class SweepWindow(qt.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(TITLE)
        self.resize(1210, 814)
        theme = STYLE_DIR / "sweep-viewer.qss"
        if theme.is_file():
            self.setStyleSheet(theme.read_text())
        layout = qt.QVBoxLayout(self)
        layout.setContentsMargins(22, 16, 22, 14)
        layout.setSpacing(10)
        header = qt.QHBoxLayout()
        header.addWidget(qt.QLabel("MOS gate sweep", objectName="title"))
        header.addWidget(qt.QLabel("   TTIHP27a    /    IHP SG13CMOS5L"))
        header.addStretch()
        for stem, (device, color, _, _) in zip(STEMS, SERIES):
            button = qt.QPushButton(f"{device} schematic")
            if self.styleSheet():
                button.setStyleSheet(f"color: {mpl.colors.to_hex(color)}")
            button.clicked.connect(lambda checked, selected=stem: show_schematic(selected))
            header.addWidget(button)
        run = qt.QPushButton("Run both", objectName="run")
        run.setToolTip("Netlist and simulate both saved schematics")
        run.clicked.connect(self.run_saved)
        header.addWidget(run)
        layout.addLayout(header)

        setup = qt.QHBoxLayout()
        self.conditions = qt.QLabel()
        setup.addWidget(self.conditions)
        setup.addStretch()
        setup.addWidget(qt.QLabel("Drain bias   |VDS|"))
        self.drain = qt.QComboBox()
        self.drain.currentIndexChanged.connect(self.select_bias)
        setup.addWidget(self.drain)
        layout.addLayout(setup)

        self.figure = Figure(figsize=(10, 3.6), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(215)
        self.canvas.mpl_connect("button_press_event", self.pick_point)
        layout.addWidget(self.canvas, 3)
        selector = qt.QHBoxLayout()
        self.bias = qt.QLabel(objectName="bias")
        self.bias.setMinimumWidth(170)
        selector.addWidget(self.bias)
        self.slider = qt.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.slider.valueChanged.connect(self.show_point)
        selector.addWidget(self.slider)
        self.counter = qt.QLabel()
        self.counter.setMinimumWidth(100)
        selector.addWidget(self.counter)
        layout.addLayout(selector)

        self.tabs = qt.QTabWidget()
        self.outputs = make_table(["Output", "NMOS expression", "NMOS value", "PMOS expression", "PMOS value"])
        self.outputs.horizontalHeader().setSectionResizeMode(1, qt.QHeaderView.ResizeMode.ResizeToContents)
        self.outputs.horizontalHeader().setSectionResizeMode(3, qt.QHeaderView.ResizeMode.ResizeToContents)
        self.outputs.setRowCount(5)
        self.outputs.verticalHeader().setMinimumSectionSize(24)
        self.outputs.verticalHeader().setSectionResizeMode(qt.QHeaderView.ResizeMode.Stretch)
        self.points = make_table(["|VGS| (V)", "N ID (µA)", "N gm (µS)", "N gm/ID (1/V)",
                                  "P ID (µA)", "P gm (µS)", "P gm/ID (1/V)"])
        self.points.cellClicked.connect(lambda row, column: self.slider.setValue(row))
        self.netlist = qt.QPlainTextEdit(readOnly=True)
        self.log = qt.QPlainTextEdit(readOnly=True)
        for panel, name in [(self.outputs, "Outputs and expressions"), (self.points, "Sweep table"),
                            (self.netlist, "SPICE netlist"), (self.log, "Run log")]:
            self.tabs.addTab(panel, name)
        self.tabs.setMinimumHeight(232)
        layout.addWidget(self.tabs, 2)
        self.status = qt.QLabel()
        layout.addWidget(self.status)
        self.load_results()
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.check_results)
        self.timer.start(1000)

    def run_saved(self):
        try:
            run_sweep()
            self.load_results()
        except (RuntimeError, ValueError, OSError) as error:
            self.log.setPlainText(str(error))
            self.tabs.setCurrentWidget(self.log)
            self.status.setText("Run failed. Plots still show the last completed sweep.")

    def check_results(self):
        if not all((HERE / f"{stem}.sch").exists() for stem in STEMS):
            self.status.setText("The design files have moved. Showing the last completed sweep.")
        elif self.timestamps() != self.modified:
            self.load_results()
        elif any((HERE / f"{stem}.sch").stat().st_mtime_ns > self.modified[i]
                 for i, stem in enumerate(STEMS)):
            self.status.setText("Schematic changed. Run both saved designs to update results.")

    def timestamps(self):
        return [(OUTPUT / f"{stem}.dat").stat().st_mtime_ns for stem in STEMS]

    def load_results(self):
        self.modified = self.timestamps()
        decks, self.widths, self.label, self.sweeps = read_sweeps(OUTPUT)
        self.netlist.setPlainText("\n\n".join(decks))
        self.log.setPlainText("\n\n".join(
            f"{stem}.log\n{(OUTPUT / (stem + '.log')).read_text()}" for stem in STEMS
        ))
        for row, quantity in enumerate(["Gate (V)", "Drain (V)", "|ID| (µA)", "gm (µS)", "gm / |ID| (1/V)"]):
            self.outputs.setItem(row, 0, qt.QTableWidgetItem("  " + quantity))
        for device, deck in enumerate(decks):
            variables = dict(re.findall(r"^let (\w+) = (.+)$", deck, re.M))
            expressions = ["v(g)", "v(d)", variables["id_mag"], variables["gm"], variables["gm_id"]]
            for row, formula in enumerate(expressions):
                self.outputs.setItem(row, 1 + 2 * device, qt.QTableWidgetItem(f"  {formula}  "))

        bias = self.drain.currentData()
        self.drain.blockSignals(True)
        self.drain.clear()
        for voltage in self.sweeps:
            self.drain.addItem(f"{voltage:.2f} V", float(voltage))
        self.drain.setCurrentIndex(max(0, self.drain.findData(bias)))
        self.drain.blockSignals(False)
        self.select_bias()

    def select_bias(self):
        old_gate = self.values[self.slider.value(), 0] if hasattr(self, "values") else 0.60
        self.values, self.n_nodes, self.p_nodes = self.sweeps[self.drain.currentData()]
        gate_v = self.values[:, 0]
        self.slider.blockSignals(True)
        self.slider.setRange(0, len(gate_v) - 1)
        self.slider.setValue(int(np.argmin(abs(gate_v - old_gate))))
        self.slider.blockSignals(False)
        self.conditions.setText(
            f"{self.label}   ·   Bulk N/P = {self.n_nodes[0, 2]:g} / {self.p_nodes[0, 2]:g} V"
            f"   ·   Step = {(gate_v[1] - gate_v[0]) * 1000:g} mV"
        )
        self.display_values = self.values * [1, 1e6, 1e6, 1, 1e6, 1e6, 1]
        self.points.setRowCount(len(gate_v))
        for row, values in enumerate(self.display_values):
            for column, value in enumerate(values):
                self.points.setItem(row, column, qt.QTableWidgetItem(f"  {value:.6g}"))

        self.figure.clear()
        self.figure.subplots_adjust(left=0.083, right=0.975, bottom=0.205, top=0.84, wspace=0.27)
        self.current, efficiency = draw_sweep(self.figure, self.values, self.widths)
        self.markers = []
        for device, (_, color, _, shape) in enumerate(SERIES):
            for axis in (self.current, efficiency):
                curve = axis.lines[device]
                marker, = axis.plot([], [], marker=shape, color=color, ms=9, mec=self.current.get_facecolor(), mew=1.4,
                                    linestyle="none", zorder=4)
                self.markers.append((marker, *curve.get_data()))
        self.cursor = self.current.axvline(gate_v[0], color=mpl.rcParams["axes.edgecolor"], alpha=0.65, lw=1.1, ls=":")
        stamp = datetime.fromtimestamp(max(self.modified) / 1e9, timezone.utc).strftime("%H:%M:%S UTC")
        self.status.setText(
            f"ngspice   /   {stamp}       Click a current curve or table row to select a point."
            "       Changing drain bias keeps the gate setting."
        )
        self.show_point(self.slider.value())

    def pick_point(self, event):
        if event.inaxes is self.current:
            self.slider.setValue(int(np.argmin(abs(self.values[:, 0] - event.xdata))))

    def show_point(self, index):
        values = self.display_values[index]
        self.bias.setText(f"|VGS|   {values[0]:.2f} V")
        self.counter.setText(f"   {index + 1} / {len(self.values)}")
        self.cursor.set_xdata([values[0], values[0]])
        for marker, x, y in self.markers:
            marker.set_data([x[index]], [y[index]])
        self.canvas.draw_idle()
        self.points.selectRow(index)
        for device, nodes in enumerate((self.n_nodes, self.p_nodes)):
            column = 2 + 2 * device
            offset = 1 + 3 * device
            for row, value in enumerate([*nodes[index, :2], *values[offset:offset + 3]]):
                label = f"{value:.2f}" if row < 2 else f"{value:.6g}"
                item = qt.QTableWidgetItem("  " + label)
                if self.styleSheet():
                    item.setForeground(QtGui.QColor(mpl.colors.to_hex(SERIES[device][1])))
                self.outputs.setItem(row, column, item)


if __name__ == "__main__":
    if "--run" in sys.argv:
        run_sweep()
    elif subprocess.run(["wmctrl", "-F", "-a", TITLE]).returncode:
        if not all((OUTPUT / f"{stem}.dat").exists() for stem in STEMS):
            run_sweep()
        app = qt.QApplication([])
        with mpl.rc_context(PLOT_STYLE):
            window = SweepWindow()
            window.show()
            sys.exit(app.exec())
