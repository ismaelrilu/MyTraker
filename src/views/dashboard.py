
from PySide6 import QtWidgets, QtCore, QtGui
from pathlib import Path

from src.views.settings import SettingsWindow
from src.views.gym_tracker import GymTrackerWindow
from src.views.bio_tracker import BioTrackerWindow
from src.views.eco_tracker import EcoTrackerWindow


# ==================================================
# BOTONES PERSONALIZADOS DE LA BARRA DE TÍTULO
# ==================================================

class TitleBarButton(QtWidgets.QPushButton):

    def __init__(self, symbol, parent=None):
        super().__init__(parent)

        self.symbol = symbol
        self.setFixedSize(38, 30)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)

    def set_symbol(self, symbol):
        self.symbol = symbol
        self.update()

    def paintEvent(self, event):

        super().paintEvent(event)

        painter = QtGui.QPainter(self)
        painter.setRenderHint(
            QtGui.QPainter.RenderHint.Antialiasing
        )

        color = QtGui.QColor("#FFFFFF") if self.underMouse() else QtGui.QColor("#9CA3AF")

        pen = QtGui.QPen(color)
        pen.setWidthF(1.5)
        pen.setCapStyle(QtCore.Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(QtCore.Qt.PenJoinStyle.RoundJoin)

        painter.setPen(pen)
        painter.setBrush(QtCore.Qt.BrushStyle.NoBrush)

        cx = self.width() / 2
        cy = self.height() / 2

        if self.symbol == "minimize":

            painter.drawLine(
                QtCore.QPointF(cx - 5, cy),
                QtCore.QPointF(cx + 5, cy)
            )

        elif self.symbol == "maximize":

            painter.drawRect(
                QtCore.QRectF(cx - 5, cy - 5, 10, 10)
            )

        elif self.symbol == "restore":

            painter.drawRect(
                QtCore.QRectF(cx - 3, cy - 5, 8, 8)
            )

            painter.drawRect(
                QtCore.QRectF(cx - 5, cy - 3, 8, 8)
            )

        elif self.symbol == "close":

            painter.drawLine(
                QtCore.QPointF(cx - 5, cy - 5),
                QtCore.QPointF(cx + 5, cy + 5)
            )

            painter.drawLine(
                QtCore.QPointF(cx + 5, cy - 5),
                QtCore.QPointF(cx - 5, cy + 5)
            )

        painter.end()


# ==================================================
# VENTANA PRINCIPAL: DASHBOARD
# ==================================================

class Dashboard(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()

        # ==================================================
        # CONFIGURACIÓN DE LA VENTANA
        # ==================================================

        self.setWindowTitle("MyTracker")

        self.setWindowFlags(
            self.windowFlags()
            | QtCore.Qt.WindowType.FramelessWindowHint
        )

        # Transparencia para las esquinas redondeadas
        self.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_TranslucentBackground,
            True
        )

        self.resize(850, 675)
        self.setMinimumSize(850, 675)

        self.drag_position = None

        # Ruta principal del proyecto
        BASE_DIR = Path(__file__).resolve().parents[2]

        # ==================================================
        # ESTILOS GENERALES
        # ==================================================

        self.setStyleSheet("""
            QMainWindow {
                background-color: transparent;
            }

            QWidget {
                color: #F1F5F9;
                font-family: Segoe UI;
            }

            QWidget#centralWidget {
                background-color: #111827;
                border-radius: 12px;
            }

            QFrame#topBar {
                background-color: #080F1E;
                border: none;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }

            QPushButton#windowButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
            }

            QPushButton#windowButton:hover {
                background-color: #26384F;
            }

            QPushButton#closeButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
            }

            QPushButton#closeButton:hover {
                background-color: #DC2626;
            }
        """)

        # ==================================================
        # WIDGET CENTRAL
        # ==================================================

        central_widget = QtWidgets.QWidget()
        central_widget.setObjectName("centralWidget")

        central_widget.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.setCentralWidget(central_widget)

        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ==================================================
        # BARRA SUPERIOR PERSONALIZADA
        # ==================================================

        top_bar = QtWidgets.QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(42)

        top_bar.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.top_bar = top_bar
        self.top_bar.installEventFilter(self)

        top_bar_layout = QtWidgets.QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(10, 5, 12, 5)
        top_bar_layout.setSpacing(5)

        # Espacio flexible para mantener los botones a la derecha
        top_bar_layout.addStretch()

        # Botón minimizar
        minimize_button = TitleBarButton("minimize")
        minimize_button.setObjectName("windowButton")
        minimize_button.clicked.connect(self.showMinimized)

        # Botón maximizar/restaurar
        self.maximize_button = TitleBarButton("maximize")
        self.maximize_button.setObjectName("windowButton")
        self.maximize_button.clicked.connect(self.toggle_maximize)

        # Botón cerrar
        close_button = TitleBarButton("close")
        close_button.setObjectName("closeButton")
        close_button.clicked.connect(self.close)

        top_bar_layout.addWidget(minimize_button)
        top_bar_layout.addWidget(self.maximize_button)
        top_bar_layout.addWidget(close_button)

        root_layout.addWidget(top_bar)

        # ==================================================
        # CONTENIDO PRINCIPAL DEL DASHBOARD
        # ==================================================

        content_widget = QtWidgets.QWidget()

        main_layout = QtWidgets.QVBoxLayout(content_widget)
        main_layout.setContentsMargins(25, 20, 25, 15)
        main_layout.setSpacing(15)

        # ==================================================
        # CABECERA: LOGO, NOMBRE Y AJUSTES
        # ==================================================

        header = QtWidgets.QHBoxLayout()
        header.setSpacing(12)

        # Logo
        logo = QtWidgets.QLabel("M")
        logo.setFixedSize(52, 52)
        logo.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        logo.setStyleSheet("""
            QLabel {
                background-color: #1E3A70;
                color: #60A5FA;
                font-size: 28px;
                font-weight: bold;
                border-radius: 14px;
            }
        """)

        # Nombre y subtítulo
        brand_layout = QtWidgets.QVBoxLayout()
        brand_layout.setSpacing(2)

        app_name = QtWidgets.QLabel("MyTracker")
        app_name.setStyleSheet("""
            color: #F9FAFB;
            font-size: 20px;
            font-weight: bold;
        """)

        app_subtitle = QtWidgets.QLabel("Personal dashboard")
        app_subtitle.setStyleSheet("""
            color: #9CA3AF;
            font-size: 16px;
        """)

        brand_layout.addWidget(app_name)
        brand_layout.addWidget(app_subtitle)

        # Botón de ajustes
        settings_button = QtWidgets.QPushButton(" Ajustes")
        settings_button.setCursor(
            QtCore.Qt.CursorShape.PointingHandCursor
        )

        # Cargar icono de ajustes
        icon_path = BASE_DIR / "resources" / "icons" / "settings.ico"
        icon = QtGui.QIcon(str(icon_path))

        settings_button.setIcon(icon)
        settings_button.setIconSize(QtCore.QSize(18, 18))

        settings_button.setStyleSheet("""
            QPushButton {
                background-color: #29445F;
                color: #F1F5F9;
                border: 2px solid #52718F;
                border-radius: 8px;
                text-align: center;
                padding: 7px 14px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #355675;
            }
        """)

        settings_button.clicked.connect(self.open_settings)

        # Organizar cabecera
        header.addWidget(logo)
        header.addLayout(brand_layout)
        header.addStretch()
        header.addWidget(settings_button)

        main_layout.addLayout(header)

        # ==================================================
        # LÍNEA DIVISORIA
        # ==================================================

        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.Shape.HLine)
        separator.setStyleSheet("color: #374151;")

        main_layout.addWidget(separator)

        # ==================================================
        # BIENVENIDA
        # ==================================================

        welcome_title = QtWidgets.QLabel("Bienvenido a MyTracker")
        welcome_title.setObjectName("welcomeTitle")

        welcome_title.setStyleSheet("""
            QLabel {
                color: #F9FAFB;
                font-size: 30px;
                font-weight: bold;
            }
        """)

        welcome_subtitle = QtWidgets.QLabel(
            "Tu espacio personal para controlar y analizar tu progreso."
        )

        welcome_subtitle.setObjectName("subtitle")

        welcome_subtitle.setStyleSheet("""
            QLabel {
                color: #9CA3AF;
                font-size: 17px;
                font-weight: normal;
            }
        """)

        main_layout.addWidget(welcome_title)
        main_layout.addSpacing(0)
        main_layout.addWidget(welcome_subtitle)

        # ==================================================
        # MÓDULOS PRINCIPALES
        # ==================================================

        modules_layout = QtWidgets.QGridLayout()
        modules_layout.setSpacing(10)
        modules_layout.setColumnStretch(0, 1)
        modules_layout.setColumnStretch(1, 1)

        # ==================================================
        # GYMTRACKER
        # ==================================================

        gym_button = QtWidgets.QPushButton()
        gym_button.setObjectName("gymButton")
        gym_button.setMinimumHeight(190)

        gym_button.setCursor(
            QtCore.Qt.CursorShape.PointingHandCursor
        )

        gym_button.setStyleSheet("""
            QPushButton {
                background-color: #1E3A5F;
                border: 1px solid #3B82F6;
                border-radius: 12px;
                padding: 0px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #264B78;
                border: 1px solid #60A5FA;
            }

            QPushButton:pressed {
                background-color: #152D4A;
            }
        """)

        gym_layout = QtWidgets.QVBoxLayout(gym_button)
        gym_layout.setContentsMargins(20, 18, 20, 18)
        gym_layout.setSpacing(6)

        # Icono
        gym_icon_path = BASE_DIR / "resources" / "icons" / "gym.ico"
        gym_icon = QtGui.QIcon(str(gym_icon_path))

        gym_icon_label = QtWidgets.QLabel()
        gym_icon_label.setPixmap(
            gym_icon.pixmap(QtCore.QSize(32, 32))
        )
        gym_icon_label.setStyleSheet("background: transparent;")

        gym_layout.addWidget(gym_icon_label)

        # Título
        gym_title = QtWidgets.QLabel("GymTracker")
        gym_title.setStyleSheet("""
            color: #60A5FA;
            font-size: 24px;
            font-weight: bold;
            background: transparent;
        """)

        gym_layout.addWidget(gym_title)

        # Descripción
        gym_description = QtWidgets.QLabel(
            "Entrenamientos, máquinas, ejercicios, series, "
            "repeticiones, cargas y running."
        )

        gym_description.setStyleSheet("""
            color: #9CA3AF;
            font-size: 15px;
            font-weight: normal;
            background: transparent;
        """)

        gym_layout.addWidget(gym_description)
        gym_layout.addStretch()

        # Entrar
        gym_enter = QtWidgets.QLabel("ENTRAR  →")
        gym_enter.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignRight
        )

        gym_enter.setStyleSheet("""
            color: #60A5FA;
            font-size: 14px;
            font-weight: bold;
            background: transparent;
        """)

        gym_layout.addWidget(gym_enter)

        gym_button.clicked.connect(self.open_gym)

        # ==================================================
        # BIOTRACKER
        # ==================================================

        bio_button = QtWidgets.QPushButton()
        bio_button.setObjectName("bioButton")
        bio_button.setMinimumHeight(190)
        bio_button.setMinimumWidth(0)

        bio_button.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Expanding
        )

        bio_button.setCursor(
            QtCore.Qt.CursorShape.PointingHandCursor
        )

        bio_button.setStyleSheet("""
            QPushButton {
                background-color: #174B4B;
                border: 1px solid #2DD4BF;
                border-radius: 12px;
                padding: 0px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #206260;
                border: 1px solid #5EEAD4;
            }

            QPushButton:pressed {
                background-color: #123D3D;
            }
        """)

        bio_layout = QtWidgets.QVBoxLayout(bio_button)
        bio_layout.setContentsMargins(20, 18, 20, 18)
        bio_layout.setSpacing(6)

        # Icono
        bio_icon_path = BASE_DIR / "resources" / "icons" / "bio.ico"
        bio_icon = QtGui.QIcon(str(bio_icon_path))

        bio_icon_label = QtWidgets.QLabel()
        bio_icon_label.setPixmap(
            bio_icon.pixmap(QtCore.QSize(32, 32))
        )
        bio_icon_label.setStyleSheet("background: transparent;")

        bio_layout.addWidget(bio_icon_label)

        # Título
        bio_title = QtWidgets.QLabel("BioTracker")
        bio_title.setStyleSheet("""
            color: #2DD4BF;
            font-size: 24px;
            font-weight: bold;
            background: transparent;
        """)

        bio_layout.addWidget(bio_title)

        # Descripción
        bio_description = QtWidgets.QLabel(
            "Peso, medidas corporales, grasa corporal y evolución."
        )

        bio_description.setWordWrap(True)

        bio_description.setStyleSheet("""
            color: #D1D5DB;
            font-size: 15px;
            font-weight: normal;
            background: transparent;
        """)

        bio_layout.addWidget(bio_description)
        bio_layout.addStretch()

        # Entrar
        bio_enter = QtWidgets.QLabel("ENTRAR  →")
        bio_enter.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignRight
        )

        bio_enter.setStyleSheet("""
            color: #2DD4BF;
            font-size: 14px;
            font-weight: bold;
            background: transparent;
        """)

        bio_layout.addWidget(bio_enter)

        bio_button.clicked.connect(self.open_bio)

        # ==================================================
        # ECOTRACKER
        # ==================================================

        eco_button = QtWidgets.QPushButton()
        eco_button.setObjectName("ecoButton")
        eco_button.setMinimumHeight(190)
        eco_button.setMinimumWidth(0)

        eco_button.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Expanding
        )

        eco_button.setCursor(
            QtCore.Qt.CursorShape.PointingHandCursor
        )

        eco_button.setStyleSheet("""
            QPushButton {
                background-color: #3B2E5A;
                border: 1px solid #A78BFA;
                border-radius: 12px;
                padding: 0px;
                text-align: left;
            }

            QPushButton:hover {
                background-color: #514078;
                border: 1px solid #C4B5FD;
            }

            QPushButton:pressed {
                background-color: #302447;
            }
        """)

        eco_layout = QtWidgets.QVBoxLayout(eco_button)
        eco_layout.setContentsMargins(20, 18, 20, 18)
        eco_layout.setSpacing(6)

        # Icono
        eco_icon_path = BASE_DIR / "resources" / "icons" / "eco.ico"
        eco_icon = QtGui.QIcon(str(eco_icon_path))

        eco_icon_label = QtWidgets.QLabel()
        eco_icon_label.setPixmap(
            eco_icon.pixmap(QtCore.QSize(32, 32))
        )
        eco_icon_label.setStyleSheet("background: transparent;")

        eco_layout.addWidget(eco_icon_label)

        # Título
        eco_title = QtWidgets.QLabel("EcoTracker")
        eco_title.setStyleSheet("""
            color: #A78BFA;
            font-size: 24px;
            font-weight: bold;
            background: transparent;
        """)

        eco_layout.addWidget(eco_title)

        # Descripción
        eco_description = QtWidgets.QLabel(
            "Ingresos, gastos, presupuestos y economía diaria."
        )

        eco_description.setWordWrap(True)

        eco_description.setStyleSheet("""
            color: #D1D5DB;
            font-size: 15px;
            font-weight: normal;
            background: transparent;
        """)

        eco_layout.addWidget(eco_description)
        eco_layout.addStretch()

        # Entrar
        eco_enter = QtWidgets.QLabel("ENTRAR  →")
        eco_enter.setAlignment(
            QtCore.Qt.AlignmentFlag.AlignRight
        )

        eco_enter.setStyleSheet("""
            color: #A78BFA;
            font-size: 14px;
            font-weight: bold;
            background: transparent;
        """)

        eco_layout.addWidget(eco_enter)

        eco_button.clicked.connect(self.open_eco)

        # ==================================================
        # ORGANIZAR TARJETAS
        # ==================================================

        modules_layout.addWidget(gym_button, 0, 0, 1, 2)
        modules_layout.addWidget(bio_button, 1, 0)
        modules_layout.addWidget(eco_button, 1, 1)

        main_layout.addLayout(modules_layout)
        main_layout.addStretch()

        # ==================================================
        # PIE DE PÁGINA
        # ==================================================

        footer_layout = QtWidgets.QHBoxLayout()

        footer_text = QtWidgets.QLabel(
            "MyTracker · Personal management"
        )

        footer_text.setObjectName("footer")

        footer_text.setStyleSheet("""
            QLabel {
                color: #9CA3AF;
                font-size: 12px;
                font-weight: normal;
            }
        """)

        version_text = QtWidgets.QLabel("v0.3.0")
        version_text.setObjectName("footer")

        version_text.setStyleSheet("""
            QLabel {
                color: #9CA3AF;
                font-size: 12px;
                font-weight: normal;
            }
        """)

        footer_layout.addWidget(footer_text)
        footer_layout.addStretch()
        footer_layout.addWidget(version_text)

        main_layout.addLayout(footer_layout)

        # Añadir el contenido debajo de la barra superior
        root_layout.addWidget(content_widget, 1)

    # ==================================================
    # ESQUINAS REDONDEADAS
    # ==================================================

    def resizeEvent(self, event):

        if self.isMaximized():

            # Al maximizar, quitar la máscara para ocupar toda la pantalla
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

    # ==================================================
    # ARRASTRAR LA VENTANA
    # ==================================================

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
                    event.buttons() & QtCore.Qt.MouseButton.LeftButton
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

    # ==================================================
    # MAXIMIZAR / RESTAURAR
    # ==================================================

    def toggle_maximize(self):

        if self.isMaximized():

            self.showNormal()
            self.maximize_button.set_symbol("maximize")

        else:

            self.showMaximized()
            self.maximize_button.set_symbol("restore")

    # ==================================================
    # ABRIR VENTANAS SECUNDARIAS
    # ==================================================

    def open_settings(self):

        self.settings_window = SettingsWindow()
        self.settings_window.show()

    def open_gym(self):

        self.gym_window = GymTrackerWindow()
        self.gym_window.show()

    def open_bio(self):

        self.bio_window = BioTrackerWindow()
        self.bio_window.show()

    def open_eco(self):

        self.eco_window = EcoTrackerWindow()
        self.eco_window.show()

    # ==================================================
    # CERRAR VENTANAS SECUNDARIAS
    # ==================================================

    def closeEvent(self, event):

        windows = [
            "settings_window",
            "gym_window",
            "bio_window",
            "eco_window"
        ]

        for window_name in windows:

            if hasattr(self, window_name):
                getattr(self, window_name).close()

        event.accept()