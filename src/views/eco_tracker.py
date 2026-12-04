
from PySide6 import QtWidgets, QtCore, QtGui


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
                border-radius: 6px;
            }

            QPushButton#closeButton {
                border-radius: 6px;
            }

            QPushButton#closeButton:hover {
                background-color: #E81123;
                border-radius: 6px;
            }
        """)

        if button_type == "close":
            self.setObjectName("closeButton")

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        pen = QtGui.QPen(QtGui.QColor("#F9FAFB"))
        pen.setWidth(1)
        painter.setPen(pen)

        rect = self.rect()
        center_x = rect.width() / 2
        center_y = rect.height() / 2

        if self.button_type == "minimize":
            painter.drawLine(
                QtCore.QPointF(center_x - 5, center_y),
                QtCore.QPointF(center_x + 5, center_y)
            )

        elif self.button_type == "maximize":
            painter.drawRect(
                QtCore.QRectF(
                    center_x - 5,
                    center_y - 5,
                    10,
                    10
                )
            )

        elif self.button_type == "restore":
            painter.drawRect(
                QtCore.QRectF(
                    center_x - 4,
                    center_y - 5,
                    9,
                    9
                )
            )
            painter.drawLine(
                QtCore.QPointF(center_x - 5, center_y - 2),
                QtCore.QPointF(center_x - 5, center_y + 5)
            )
            painter.drawLine(
                QtCore.QPointF(center_x - 5, center_y + 5),
                QtCore.QPointF(center_x + 2, center_y + 5)
            )

        elif self.button_type == "close":
            painter.drawLine(
                QtCore.QPointF(center_x - 5, center_y - 5),
                QtCore.QPointF(center_x + 5, center_y + 5)
            )
            painter.drawLine(
                QtCore.QPointF(center_x + 5, center_y - 5),
                QtCore.QPointF(center_x - 5, center_y + 5)
            )

        painter.end()


class EcoTrackerWindow(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()

        # Configuración de la ventana
        self.setWindowTitle("MyTracker - EcoTracker")
        self.setWindowFlags(
            QtCore.Qt.WindowType.FramelessWindowHint
            | QtCore.Qt.WindowType.Window
        )
        self.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.resize(1000, 700)
        self.setMinimumSize(850, 600)

        self.drag_position = None

        # Estilos generales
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
        """)

        # Widget central
        central_widget = QtWidgets.QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        # Layout principal
        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # -------------------------------------------------
        # BARRA SUPERIOR PERSONALIZADA
        # -------------------------------------------------

        self.top_bar = QtWidgets.QFrame()
        self.top_bar.setObjectName("topBar")
        self.top_bar.setFixedHeight(42)
        self.top_bar.installEventFilter(self)

        top_bar_layout = QtWidgets.QHBoxLayout(self.top_bar)
        top_bar_layout.setContentsMargins(0, 5, 5, 0)
        top_bar_layout.setSpacing(0)

        top_bar_layout.addStretch()

        self.minimize_button = TitleBarButton("minimize")
        self.maximize_button = TitleBarButton("maximize")
        self.close_button = TitleBarButton("close")

        self.minimize_button.clicked.connect(self.showMinimized)
        self.maximize_button.clicked.connect(self.toggle_maximize)
        self.close_button.clicked.connect(self.close)

        top_bar_layout.addWidget(self.minimize_button)
        top_bar_layout.addWidget(self.maximize_button)
        top_bar_layout.addWidget(self.close_button)

        root_layout.addWidget(self.top_bar)

        # -------------------------------------------------
        # CONTENIDO DE ECOTRACKER
        # -------------------------------------------------

        content_widget = QtWidgets.QWidget()

        main_layout = QtWidgets.QVBoxLayout(content_widget)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(15)

        # Título
        title = QtWidgets.QLabel("EcoTracker")
        title.setStyleSheet("""
            color: #F9FAFB;
            font-size: 30px;
            font-weight: bold;
        """)

        main_layout.addWidget(title)

        # Subtítulo
        subtitle = QtWidgets.QLabel(
            "Controla tus ingresos, gastos y analiza tu economía."
        )
        subtitle.setStyleSheet("""
            color: #9CA3AF;
            font-size: 16px;
        """)

        main_layout.addWidget(subtitle)

        main_layout.addStretch()

        root_layout.addWidget(content_widget)

    # -------------------------------------------------
    # MAXIMIZAR Y RESTAURAR
    # -------------------------------------------------

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
            self.maximize_button.button_type = "maximize"
        else:
            self.showMaximized()
            self.maximize_button.button_type = "restore"

        self.maximize_button.update()

    # -------------------------------------------------
    # ARRASTRAR LA VENTANA
    # -------------------------------------------------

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

    # -------------------------------------------------
    # ESQUINAS REDONDEADAS
    # -------------------------------------------------

    def resizeEvent(self, event):

        if self.isMaximized():
            self.clearMask()

        else:
            path = QtGui.QPainterPath()
            path.addRoundedRect(
                QtGui.QRectF(self.rect()),
                12,
                12
            )

            region = QtGui.QRegion(
                path.toFillPolygon().toPolygon()
            )

            self.setMask(region)

        super().resizeEvent(event)