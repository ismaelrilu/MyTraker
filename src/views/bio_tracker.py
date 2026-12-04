
import sys
import sqlite3
from pathlib import Path
from datetime import date

from PySide6 import QtWidgets, QtCore, QtGui


# =========================================================
# BASE DE DATOS
# =========================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]
DB_DIR = PROJECT_DIR / "src" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "biotracker.db"


class BioDatabase:

    def __init__(self):
        self.connection = sqlite3.connect(DB_PATH)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS profile (
                id INTEGER PRIMARY KEY,
                height REAL,
                sex TEXT,
                birth_date TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                measurement_date TEXT NOT NULL,
                weight REAL,
                bmi REAL,
                body_fat REAL,
                muscle REAL,
                water REAL,
                bone REAL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT
            )
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO profile
            (id, height, sex, birth_date)
            VALUES (1, 170, 'Hombre', '2002-01-01')
        """)

        cursor.execute("""
            INSERT OR IGNORE INTO settings
            (setting_key, setting_value)
            VALUES ('card_order', 'weight,bmi,fat,muscle,water,bone')
        """)

        self.connection.commit()

    def get_profile(self):
        return self.connection.execute(
            "SELECT * FROM profile WHERE id = 1"
        ).fetchone()

    def save_profile(self, height, sex, birth_date):
        self.connection.execute("""
            UPDATE profile
            SET height = ?, sex = ?, birth_date = ?
            WHERE id = 1
        """, (height, sex, birth_date))

        self.connection.commit()

    def add_measurement(self, values):
        profile = self.get_profile()

        height = profile["height"] / 100
        bmi = values["weight"] / (height ** 2)

        self.connection.execute("""
            INSERT INTO measurements (
                measurement_date,
                weight,
                bmi,
                body_fat,
                muscle,
                water,
                bone
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            values["date"],
            values["weight"],
            bmi,
            values.get("fat"),
            values.get("muscle"),
            values.get("water"),
            values.get("bone")
        ))

        self.connection.commit()

    def get_measurements(self):
        return self.connection.execute("""
            SELECT * FROM measurements
            ORDER BY measurement_date ASC, id ASC
        """).fetchall()

    def get_card_order(self):
        result = self.connection.execute("""
            SELECT setting_value FROM settings
            WHERE setting_key = 'card_order'
        """).fetchone()

        if result and result["setting_value"]:
            return result["setting_value"].split(",")

        return ["weight", "bmi", "fat", "muscle", "water", "bone"]

    def save_card_order(self, order):
        self.connection.execute("""
            UPDATE settings
            SET setting_value = ?
            WHERE setting_key = 'card_order'
        """, (",".join(order),))

        self.connection.commit()


# =========================================================
# BOTONES DE LA BARRA SUPERIOR
# =========================================================

class TitleBarButton(QtWidgets.QPushButton):

    def __init__(self, button_type, parent=None):
        super().__init__(parent)

        self.button_type = button_type
        self.setFixedSize(38, 30)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)

        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 6px;
            }

            QPushButton:hover {
                background-color: #26364F;
            }

            QPushButton#closeButton:hover {
                background-color: #E81123;
            }
        """)

        if button_type == "close":
            self.setObjectName("closeButton")

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QtGui.QPainter(self)
        painter.setRenderHint(
            QtGui.QPainter.RenderHint.Antialiasing
        )

        pen = QtGui.QPen(QtGui.QColor("#F9FAFB"))
        pen.setWidth(1)
        painter.setPen(pen)

        rect = self.rect()
        x = rect.width() / 2
        y = rect.height() / 2

        if self.button_type == "minimize":
            painter.drawLine(
                QtCore.QPointF(x - 5, y),
                QtCore.QPointF(x + 5, y)
            )

        elif self.button_type == "maximize":
            painter.drawRect(
                QtCore.QRectF(x - 5, y - 5, 10, 10)
            )

        elif self.button_type == "restore":
            painter.drawRect(
                QtCore.QRectF(x - 4, y - 5, 9, 9)
            )
            painter.drawLine(
                QtCore.QPointF(x - 5, y - 2),
                QtCore.QPointF(x - 5, y + 5)
            )
            painter.drawLine(
                QtCore.QPointF(x - 5, y + 5),
                QtCore.QPointF(x + 2, y + 5)
            )

        elif self.button_type == "close":
            painter.drawLine(
                QtCore.QPointF(x - 5, y - 5),
                QtCore.QPointF(x + 5, y + 5)
            )
            painter.drawLine(
                QtCore.QPointF(x + 5, y - 5),
                QtCore.QPointF(x - 5, y + 5)
            )

        painter.end()


# =========================================================
# GRÁFICA PERSONALIZADA
# =========================================================

class BodyChart(QtWidgets.QWidget):

    def __init__(self, title, unit, color, parent=None):
        super().__init__(parent)

        self.title = title
        self.unit = unit
        self.color = QtGui.QColor(color)
        self.values = []

        self.setMinimumHeight(190)

    def set_values(self, values):
        self.values = values
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QtGui.QPainter(self)
        painter.setRenderHint(
            QtGui.QPainter.RenderHint.Antialiasing
        )

        rect = self.rect()
        margin_left = 48
        margin_right = 15
        margin_top = 15
        margin_bottom = 35

        chart_width = rect.width() - margin_left - margin_right
        chart_height = rect.height() - margin_top - margin_bottom

        painter.setPen(QtGui.QPen(QtGui.QColor("#334155"), 1))

        if not self.values:
            painter.setPen(QtGui.QColor("#9CA3AF"))
            painter.drawText(
                rect,
                QtCore.Qt.AlignmentFlag.AlignCenter,
                "Todavía no hay mediciones registradas"
            )
            painter.end()
            return

        numeric_values = [v for v in self.values if v is not None]

        if not numeric_values:
            painter.end()
            return

        minimum = min(numeric_values)
        maximum = max(numeric_values)

        if minimum == maximum:
            minimum -= 1
            maximum += 1

        padding = (maximum - minimum) * 0.15
        minimum -= padding
        maximum += padding

        # Líneas horizontales
        for i in range(5):
            y = margin_top + chart_height * i / 4

            painter.drawLine(
                int(margin_left),
                int(y),
                int(margin_left + chart_width),
                int(y)
            )

            value = maximum - (maximum - minimum) * i / 4

            painter.setPen(QtGui.QColor("#9CA3AF"))
            painter.drawText(
                QtCore.QRectF(0, y - 10, 42, 20),
                QtCore.Qt.AlignmentFlag.AlignRight
                | QtCore.Qt.AlignmentFlag.AlignVCenter,
                f"{value:.1f}"
            )

            painter.setPen(QtGui.QPen(QtGui.QColor("#334155"), 1))

        # Coordenadas de los puntos
        points = []

        for index, value in enumerate(self.values):
            if value is None:
                continue

            if len(self.values) == 1:
                x = margin_left + chart_width / 2
            else:
                x = margin_left + (
                    chart_width * index / (len(self.values) - 1)
                )

            y = margin_top + (
                (maximum - value) / (maximum - minimum)
            ) * chart_height

            points.append(QtCore.QPointF(x, y))

        # Línea de la gráfica
        if len(points) > 1:
            pen = QtGui.QPen(self.color, 2.5)
            painter.setPen(pen)

            for i in range(len(points) - 1):
                painter.drawLine(points[i], points[i + 1])

        # Puntos
        painter.setBrush(self.color)
        painter.setPen(QtCore.Qt.PenStyle.NoPen)

        for point in points:
            painter.drawEllipse(point, 4, 4)

        # Etiquetas del eje temporal
        painter.setPen(QtGui.QColor("#9CA3AF"))

        if len(self.values) == 1:
            indices = [0]
        elif len(self.values) <= 5:
            indices = list(range(len(self.values)))
        else:
            indices = [
                0,
                len(self.values) // 2,
                len(self.values) - 1
            ]

        for index in indices:
            if len(self.values) == 1:
                x = margin_left + chart_width / 2
            else:
                x = margin_left + (
                    chart_width * index / (len(self.values) - 1)
                )

            painter.drawText(
                QtCore.QRectF(x - 35, rect.height() - 25, 70, 20),
                QtCore.Qt.AlignmentFlag.AlignCenter,
                str(index + 1)
            )

        painter.end()


# =========================================================
# TARJETAS DE LAS GRÁFICAS
# =========================================================

class ChartCard(QtWidgets.QFrame):

    drag_requested = QtCore.Signal(str)
    drop_requested = QtCore.Signal(str, str)

    def __init__(self, metric_id, title, unit, color):
        super().__init__()

        self.metric_id = metric_id
        self.drag_start = None

        self.setAcceptDrops(True)
        self.setMinimumHeight(280)

        self.setStyleSheet("""
            QFrame {
                background-color: #1B304B;
                border: 1px solid #334155;
                border-radius: 12px;
            }
        """)

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        header = QtWidgets.QHBoxLayout()

        self.title_label = QtWidgets.QLabel(title)
        self.title_label.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #F9FAFB;
        """)

        self.drag_label = QtWidgets.QLabel("⠿")
        self.drag_label.setStyleSheet("""
            color: #9CA3AF;
            font-size: 22px;
        """)

        header.addWidget(self.title_label)
        header.addStretch()
        header.addWidget(self.drag_label)

        layout.addLayout(header)

        self.chart = BodyChart(title, unit, color)
        layout.addWidget(self.chart)

    def set_values(self, values):
        self.chart.set_values(values)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.drag_start = event.position().toPoint()

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if (
            self.drag_start is not None
            and event.buttons() & QtCore.Qt.MouseButton.LeftButton
        ):
            distance = (
                event.position().toPoint() - self.drag_start
            ).manhattanLength()

            if distance >= QtWidgets.QApplication.startDragDistance():
                drag = QtGui.QDrag(self)
                mime = QtCore.QMimeData()
                mime.setText(self.metric_id)
                drag.setMimeData(mime)

                drag.exec(
                    QtCore.Qt.DropAction.MoveAction
                )

        super().mouseMoveEvent(event)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        source = event.mimeData().text()

        if source != self.metric_id:
            self.drop_requested.emit(source, self.metric_id)

        event.acceptProposedAction()


# =========================================================
# VENTANA DE NUEVA MEDICIÓN
# =========================================================

class NewMeasurementDialog(QtWidgets.QDialog):

    def __init__(self, selected_metrics, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Nueva medición")
        self.setMinimumWidth(380)

        self.setStyleSheet("""
            QDialog {
                background-color: #14243D;
            }

            QLabel {
                color: #F9FAFB;
            }

            QLineEdit, QDateEdit {
                background-color: #1B304B;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 8px;
                color: #F9FAFB;
            }

            QPushButton {
                background-color: #0D9488;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #0F766E;
            }
        """)

        self.selected_metrics = selected_metrics
        self.inputs = {}

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(13)

        title = QtWidgets.QLabel("Registrar medición")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
        """)

        layout.addWidget(title)

        layout.addWidget(QtWidgets.QLabel("Fecha"))

        self.date_input = QtWidgets.QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setDate(QtCore.QDate.currentDate())

        layout.addWidget(self.date_input)

        fields = {
            "weight": ("Peso (kg)", "Ej. 65.5"),
            "fat": ("Grasa corporal (%)", "Ej. 18.5"),
            "muscle": ("Masa muscular (%)", "Ej. 42"),
            "water": ("Agua corporal (%)", "Ej. 55"),
            "bone": ("Masa ósea (kg)", "Ej. 3.2")
        }

        # El peso siempre se solicita porque permite calcular el IMC.
        required_fields = set(selected_metrics)
        required_fields.add("weight")

        for key, (label, placeholder) in fields.items():

            if key not in required_fields:
                continue

            layout.addWidget(QtWidgets.QLabel(label))

            field = QtWidgets.QLineEdit()
            field.setPlaceholderText(placeholder)

            layout.addWidget(field)
            self.inputs[key] = field

        self.error_label = QtWidgets.QLabel("")
        self.error_label.setStyleSheet("color: #F87171;")
        layout.addWidget(self.error_label)

        save_button = QtWidgets.QPushButton("Registrar medición")
        save_button.clicked.connect(self.validate_and_accept)

        layout.addWidget(save_button)

    def validate_and_accept(self):
        for key, field in self.inputs.items():

            text = field.text().strip().replace(",", ".")

            if not text:
                self.error_label.setText(
                    "Completa todos los campos."
                )
                return

            try:
                value = float(text)
            except ValueError:
                self.error_label.setText(
                    "Introduce valores numéricos válidos."
                )
                return

            if value <= 0:
                self.error_label.setText(
                    "Los valores deben ser mayores que cero."
                )
                return

        self.accept()

    def get_values(self):
        values = {
            "date": self.date_input.date().toString("yyyy-MM-dd")
        }

        for key, field in self.inputs.items():
            values[key] = float(
                field.text().strip().replace(",", ".")
            )

        return values


# =========================================================
# VENTANA PRINCIPAL DE BIOTRACKER
# =========================================================

class BioTrackerWindow(QtWidgets.QMainWindow):

    METRICS = {
        "weight": {
            "name": "Peso",
            "unit": "kg",
            "color": "#2DD4BF",
            "column": "weight"
        },
        "bmi": {
            "name": "IMC",
            "unit": "",
            "color": "#60A5FA",
            "column": "bmi"
        },
        "fat": {
            "name": "Grasa corporal",
            "unit": "%",
            "color": "#F59E0B",
            "column": "body_fat"
        },
        "muscle": {
            "name": "Masa muscular",
            "unit": "%",
            "color": "#A78BFA",
            "column": "muscle"
        },
        "water": {
            "name": "Agua corporal",
            "unit": "%",
            "color": "#38BDF8",
            "column": "water"
        },
        "bone": {
            "name": "Masa ósea",
            "unit": "kg",
            "color": "#F472B6",
            "column": "bone"
        }
    }

    def __init__(self):
        super().__init__()

        self.database = BioDatabase()

        self.card_order = self.database.get_card_order()

        self.selected_metrics = {
            "weight",
            "bmi",
            "muscle"
        }

        self.cards = {}

        self.setWindowTitle("MyTracker - BioTracker")

        self.setWindowFlags(
            QtCore.Qt.WindowType.FramelessWindowHint
            | QtCore.Qt.WindowType.Window
        )

        self.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setMinimumSize(850, 600)

        self.drag_position = None

        self.setStyleSheet("""
            QMainWindow {
                background-color: transparent;
            }

            QWidget {
                color: #F9FAFB;
                font-family: Segoe UI;
            }

            QWidget#centralWidget {
                background-color: #14243D;
                border-radius: 12px;
            }

            QFrame#topBar {
                background-color: #080F1E;
                border: none;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }

            QFrame#divider {
                background-color: #334155;
                border: none;
                max-height: 1px;
            }

            QFrame#panel {
                background-color: #1B304B;
                border: 1px solid #334155;
                border-radius: 12px;
            }

            QLineEdit, QComboBox, QDateEdit {
                background-color: #14243D;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 7px;
                color: #F9FAFB;
            }

            QCheckBox {
                spacing: 9px;
                color: #F9FAFB;
            }

            QCheckBox::indicator {
                width: 36px;
                height: 19px;
                border-radius: 9px;
                background-color: #475569;
            }

            QCheckBox::indicator:checked {
                background-color: #0D9488;
            }

            QPushButton#newEntryButton {
                background-color: #0D9488;
                border: none;
                border-radius: 7px;
                padding: 11px;
                font-weight: bold;
            }

            QPushButton#newEntryButton:hover {
                background-color: #0F766E;
            }

            QScrollArea {
                border: none;
                background-color: transparent;
            }

            QScrollBar:vertical {
                background-color: #14243D;
                width: 9px;
                margin: 2px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical {
                background-color: #475569;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #64748B;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.build_interface()

        self.load_profile()
        self.refresh_charts()

        # Abrir maximizado después de construir la interfaz.
        self.showMaximized()

    # -----------------------------------------------------
    # CONSTRUCCIÓN DE LA INTERFAZ
    # -----------------------------------------------------

    def build_interface(self):

        central_widget = QtWidgets.QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Barra superior
        self.top_bar = QtWidgets.QFrame()
        self.top_bar.setObjectName("topBar")
        self.top_bar.setFixedHeight(42)
        self.top_bar.installEventFilter(self)

        top_layout = QtWidgets.QHBoxLayout(self.top_bar)
        top_layout.setContentsMargins(0, 5, 5, 0)
        top_layout.setSpacing(0)

        top_layout.addStretch()

        self.minimize_button = TitleBarButton("minimize")
        self.maximize_button = TitleBarButton("restore")
        self.close_button = TitleBarButton("close")

        self.minimize_button.clicked.connect(self.showMinimized)
        self.maximize_button.clicked.connect(self.toggle_maximize)
        self.close_button.clicked.connect(self.close)

        top_layout.addWidget(self.minimize_button)
        top_layout.addWidget(self.maximize_button)
        top_layout.addWidget(self.close_button)

        root_layout.addWidget(self.top_bar)

        # Contenido general
        content = QtWidgets.QWidget()

        content_layout = QtWidgets.QVBoxLayout(content)
        content_layout.setContentsMargins(30, 20, 30, 25)
        content_layout.setSpacing(15)

        # Cabecera
        header = QtWidgets.QHBoxLayout()
        header.setSpacing(12)

        logo_container = QtWidgets.QLabel()
        logo_container.setFixedSize(52, 52)
        logo_container.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignCenter
        )

        logo_container.setStyleSheet("""
            background-color: #174B4B;
            border: none;
            border-radius: 10px;
        """)

        logo = QtWidgets.QLabel(logo_container)
        logo.setFixedSize(34, 34)
        logo.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignCenter
        )

        logo.setPixmap(
            QtGui.QIcon(
                str(PROJECT_DIR / "resources" / "icons" / "bio.ico")
            ).pixmap(34, 34)
        )

        logo_layout = QtWidgets.QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.addWidget(
            logo,
            alignment=QtCore.Qt.AlignmentFlag.AlignCenter
        )

        header.addWidget(logo_container)

        brand_title = QtWidgets.QLabel("BioTracker")
        brand_title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            color: #F9FAFB;
        """)

        header.addWidget(brand_title)
        header.addStretch()

        content_layout.addLayout(header)

        divider = QtWidgets.QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)

        content_layout.addWidget(divider)

        # Dos columnas
        columns = QtWidgets.QHBoxLayout()
        columns.setSpacing(18)

        self.build_left_panel()
        self.build_right_panel()

        columns.addWidget(self.left_panel)
        columns.addWidget(self.right_panel, 1)

        content_layout.addLayout(columns, 1)

        root_layout.addWidget(content)

    # -----------------------------------------------------
    # COLUMNA IZQUIERDA
    # -----------------------------------------------------

    def build_left_panel(self):

        self.left_panel = QtWidgets.QWidget()
        self.left_panel.setFixedWidth(290)

        left_layout = QtWidgets.QVBoxLayout(self.left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(15)

        # Parámetros personales
        profile_panel = QtWidgets.QFrame()
        profile_panel.setObjectName("panel")

        profile_layout = QtWidgets.QVBoxLayout(profile_panel)
        profile_layout.setContentsMargins(16, 15, 16, 15)
        profile_layout.setSpacing(10)

        profile_title = QtWidgets.QLabel("Parámetros personales")
        profile_title.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        profile_layout.addWidget(profile_title)

        profile_layout.addWidget(QtWidgets.QLabel("Altura (cm)"))

        self.height_input = QtWidgets.QLineEdit()
        self.height_input.setPlaceholderText("Ej. 170")

        profile_layout.addWidget(self.height_input)

        profile_layout.addWidget(QtWidgets.QLabel("Sexo"))

        self.sex_input = QtWidgets.QComboBox()
        self.sex_input.addItems([
            "Hombre",
            "Mujer",
            "Otro / Prefiero no indicarlo"
        ])

        profile_layout.addWidget(self.sex_input)

        profile_layout.addWidget(
            QtWidgets.QLabel("Fecha de nacimiento")
        )

        self.birth_input = QtWidgets.QDateEdit()
        self.birth_input.setCalendarPopup(True)
        self.birth_input.setDisplayFormat("dd/MM/yyyy")

        profile_layout.addWidget(self.birth_input)

        save_profile_button = QtWidgets.QPushButton(
            "Guardar parámetros"
        )

        save_profile_button.clicked.connect(self.save_profile)

        profile_layout.addWidget(save_profile_button)

        left_layout.addWidget(profile_panel)

        # Indicadores
        metrics_panel = QtWidgets.QFrame()
        metrics_panel.setObjectName("panel")

        metrics_layout = QtWidgets.QVBoxLayout(metrics_panel)
        metrics_layout.setContentsMargins(16, 15, 16, 15)
        metrics_layout.setSpacing(12)

        metrics_title = QtWidgets.QLabel("Indicadores")
        metrics_title.setStyleSheet(
            "font-size: 15px; font-weight: bold;"
        )

        metrics_layout.addWidget(metrics_title)

        self.metric_checks = {}

        for metric_id, metric in self.METRICS.items():

            checkbox = QtWidgets.QCheckBox(metric["name"])

            checkbox.setChecked(
                metric_id in self.selected_metrics
            )

            checkbox.stateChanged.connect(
                self.update_selected_metrics
            )

            metrics_layout.addWidget(checkbox)

            self.metric_checks[metric_id] = checkbox

        left_layout.addWidget(metrics_panel)

        # Nueva entrada
        self.new_entry_button = QtWidgets.QPushButton(
            "+  Nueva entrada"
        )

        self.new_entry_button.setObjectName("newEntryButton")
        self.new_entry_button.setCursor(
            QtCore.Qt.CursorShape.PointingHandCursor
        )

        self.new_entry_button.clicked.connect(
            self.open_new_measurement
        )

        left_layout.addWidget(self.new_entry_button)

        left_layout.addStretch()

    # -----------------------------------------------------
    # COLUMNA DERECHA
    # -----------------------------------------------------

    def build_right_panel(self):

        self.right_panel = QtWidgets.QWidget()

        right_layout = QtWidgets.QVBoxLayout(self.right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.scroll_area = QtWidgets.QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.cards_container = QtWidgets.QWidget()

        self.cards_grid = QtWidgets.QGridLayout(
            self.cards_container
        )

        self.cards_grid.setContentsMargins(2, 2, 10, 2)
        self.cards_grid.setSpacing(15)

        self.cards_grid.setColumnStretch(0, 1)
        self.cards_grid.setColumnStretch(1, 1)

        self.scroll_area.setWidget(self.cards_container)

        right_layout.addWidget(self.scroll_area)

        self.rebuild_cards()

    # -----------------------------------------------------
    # PERFIL PERSONAL
    # -----------------------------------------------------

    def load_profile(self):

        profile = self.database.get_profile()

        if profile is None:
            return

        self.height_input.setText(
            str(profile["height"] or "")
        )

        index = self.sex_input.findText(profile["sex"])

        if index >= 0:
            self.sex_input.setCurrentIndex(index)

        birth_date = QtCore.QDate.fromString(
            profile["birth_date"],
            "yyyy-MM-dd"
        )

        if birth_date.isValid():
            self.birth_input.setDate(birth_date)

    def save_profile(self):

        try:
            height = float(
                self.height_input.text().replace(",", ".")
            )

            if height <= 0:
                raise ValueError

        except ValueError:
            QtWidgets.QMessageBox.warning(
                self,
                "Parámetros personales",
                "Introduce una altura válida."
            )
            return

        sex = self.sex_input.currentText()

        birth_date = self.birth_input.date().toString(
            "yyyy-MM-dd"
        )

        self.database.save_profile(
            height,
            sex,
            birth_date
        )

        self.refresh_charts()

        QtWidgets.QMessageBox.information(
            self,
            "BioTracker",
            "Parámetros guardados correctamente."
        )

    # -----------------------------------------------------
    # INDICADORES
    # -----------------------------------------------------

    def update_selected_metrics(self):

        self.selected_metrics = {
            metric_id
            for metric_id, checkbox in self.metric_checks.items()
            if checkbox.isChecked()
        }

        self.rebuild_cards()
        self.refresh_charts()

    # -----------------------------------------------------
    # REORGANIZACIÓN DE TARJETAS
    # -----------------------------------------------------

    def rebuild_cards(self):

        while self.cards_grid.count():
            item = self.cards_grid.takeAt(0)

            widget = item.widget()

            if widget:
                widget.setParent(None)

        self.cards = {}

        visible_order = [
            metric_id
            for metric_id in self.card_order
            if metric_id in self.selected_metrics
        ]

        for metric_id in self.selected_metrics:
            if metric_id not in visible_order:
                visible_order.append(metric_id)

        for metric_id in visible_order:

            metric = self.METRICS[metric_id]

            card = ChartCard(
                metric_id,
                metric["name"],
                metric["unit"],
                metric["color"]
            )

            card.drop_requested.connect(
                self.swap_cards
            )

            self.cards[metric_id] = card

        self.card_order = visible_order

        self.reposition_cards()

    def reposition_cards(self):

        while self.cards_grid.count():
            self.cards_grid.takeAt(0)

        for index, metric_id in enumerate(self.card_order):

            if metric_id not in self.cards:
                continue

            row = index // 2
            column = index % 2

            self.cards_grid.addWidget(
                self.cards[metric_id],
                row,
                column
            )

        self.database.save_card_order(self.card_order)

    def swap_cards(self, source, target):

        if source not in self.card_order:
            return

        if target not in self.card_order:
            return

        source_index = self.card_order.index(source)
        target_index = self.card_order.index(target)

        self.card_order[source_index], self.card_order[target_index] = (
            self.card_order[target_index],
            self.card_order[source_index]
        )

        self.reposition_cards()

    # -----------------------------------------------------
    # NUEVA MEDICIÓN
    # -----------------------------------------------------

    def open_new_measurement(self):

        if not self.selected_metrics:
            QtWidgets.QMessageBox.warning(
                self,
                "Nueva entrada",
                "Selecciona al menos un indicador."
            )
            return

        profile = self.database.get_profile()

        if not profile["height"]:
            QtWidgets.QMessageBox.warning(
                self,
                "Nueva entrada",
                "Primero debes configurar tu altura."
            )
            return

        dialog = NewMeasurementDialog(
            self.selected_metrics,
            self
        )

        if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted:

            values = dialog.get_values()

            self.database.add_measurement(values)

            self.refresh_charts()

            QtWidgets.QMessageBox.information(
                self,
                "BioTracker",
                "Medición registrada correctamente."
            )

    # -----------------------------------------------------
    # ACTUALIZAR GRÁFICAS
    # -----------------------------------------------------

    def refresh_charts(self):

        measurements = self.database.get_measurements()

        for metric_id, card in self.cards.items():

            column = self.METRICS[metric_id]["column"]

            values = [
                row[column]
                for row in measurements
            ]

            card.set_values(values)

    # -----------------------------------------------------
    # MAXIMIZAR Y RESTAURAR
    # -----------------------------------------------------

    def toggle_maximize(self):

        if self.isMaximized():
            self.showNormal()
            self.maximize_button.button_type = "maximize"
        else:
            self.showMaximized()
            self.maximize_button.button_type = "restore"

        self.maximize_button.update()

    # -----------------------------------------------------
    # ARRASTRAR LA VENTANA
    # -----------------------------------------------------

    def eventFilter(self, watched, event):

        if watched is self.top_bar:

            if event.type() == QtCore.QEvent.Type.MouseButtonPress:

                if event.button() == QtCore.Qt.MouseButton.LeftButton:

                    if not self.isMaximized():
                        self.drag_position = (
                            event.globalPosition().toPoint()
                            - self.frameGeometry().topLeft()
                        )

                    return True

            elif event.type() == QtCore.QEvent.Type.MouseMove:

                if (
                    event.buttons()
                    & QtCore.Qt.MouseButton.LeftButton
                    and self.drag_position is not None
                    and not self.isMaximized()
                ):
                    self.move(
                        event.globalPosition().toPoint()
                        - self.drag_position
                    )

                    return True

            elif event.type() == QtCore.QEvent.Type.MouseButtonRelease:

                self.drag_position = None
                return True

        return super().eventFilter(watched, event)

    # -----------------------------------------------------
    # ESQUINAS REDONDEADAS
    # -----------------------------------------------------

    def resizeEvent(self, event):

        if self.isMaximized():
            self.clearMask()

        else:
            path = QtGui.QPainterPath()

            path.addRoundedRect(
                QtCore.QRectF(self.rect()),
                12,
                12
            )

            region = QtGui.QRegion(
                path.toFillPolygon().toPolygon()
            )

            self.setMask(region)

        super().resizeEvent(event)