
from pathlib import Path
from PySide6 import QtWidgets, QtCore, QtGui, QtSvg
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
# INTERRUPTOR PERSONALIZADO CON ANIMACIÓN
# ==================================================

class AnimatedSwitch(QtWidgets.QAbstractButton):
    """Interruptor tipo toggle con una pequeña animación de desplazamiento."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(44, 24)
        self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(QtCore.Qt.FocusPolicy.NoFocus)

        self._offset = 3.0
        self._animation = QtCore.QPropertyAnimation(self, b"offset", self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self.toggled.connect(self._animate_toggle)

    def _get_offset(self):
        return self._offset

    def _set_offset(self, value):
        self._offset = float(value)
        self.update()

    offset = QtCore.Property(float, _get_offset, _set_offset)

    def _animate_toggle(self, checked):
        self._animation.stop()
        self._animation.setStartValue(self._offset)
        self._animation.setEndValue(self.width() - 21.0 if checked else 3.0)
        self._animation.start()

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        track_color = QtGui.QColor("#3B82F6" if self.isChecked() else "#475569")
        painter.setPen(QtCore.Qt.PenStyle.NoPen)
        painter.setBrush(track_color)
        painter.drawRoundedRect(QtCore.QRectF(0, 0, self.width(), self.height()), 12, 12)

        painter.setBrush(QtGui.QColor("#FFFFFF"))
        painter.drawEllipse(QtCore.QRectF(self._offset, 3, 18, 18))
        painter.end()


def load_settings_svg_icon(path, color="#C4CDD8"):
    """Carga un SVG y sustituye currentColor por un color visible en el tema oscuro."""
    path = Path(path)
    if not path.exists():
        return QtGui.QIcon()

    svg_data = path.read_bytes().replace(b"currentColor", color.encode("utf-8"))
    renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_data))
    pixmap = QtGui.QPixmap(24, 24)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QtGui.QIcon(pixmap)


# ==================================================
# VENTANA DE AJUSTES
# ==================================================

class SettingsWindow(QtWidgets.QMainWindow):

    def __init__(self):
        super().__init__()

        # Configuración de la ventana
        self.setWindowTitle("MyTracker - Ajustes")

        self.setWindowFlags(
            self.windowFlags()
            | QtCore.Qt.WindowType.FramelessWindowHint
        )

        # Permitir transparencia alrededor de las esquinas
        self.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_TranslucentBackground,
            True
        )

        self.resize(850, 650)
        self.setMinimumSize(850, 600)

        self.drag_position = None

        # Estilos generales
        self.setStyleSheet("""
            QMainWindow {
                background-color: transparent;
            }

            QWidget {
                color: #F1F5F9;
                font-family: Segoe UI;
                font-size: 13px;
            }

            QWidget#centralWidget {
                background-color: #14243D;
                border-radius: 12px;
            }

            QLabel#sidebarTitle {
                color: #60A5FA;
                font-size: 15px;
                font-weight: bold;
            }

            QLabel#pageTitle {
                color: #F9FAFB;
                font-size: 22px;
                font-weight: bold;
            }

            QLabel#sectionTitle {
                color: #F1F5F9;
                font-size: 15px;
                font-weight: bold;
                padding-top: 4px;
                padding-bottom: 3px;
            }

            QLabel#description {
                color: #9CA3AF;
                font-size: 12px;
            }

            QLabel#optionTitle {
                color: #E5E7EB;
                font-size: 14px;
            }

            QLabel#optionDescription {
                color: #9CA3AF;
                font-size: 12px;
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

            QPushButton#settingsActionButton {
                background-color: #26384F;
                color: #F1F5F9;
                border: 1px solid #405875;
                border-radius: 5px;
                padding: 8px 12px;
            }

            QPushButton#settingsActionButton:hover {
                background-color: #355675;
                border: 1px solid #60A5FA;
            }

            QPushButton#defaultSettingsButton {
                background-color: #26384F;
                color: #DCE6F2;
                border: 1px solid #405875;
                border-radius: 6px;
                padding: 8px 10px;
                font-size: 13px;
                font-weight: 600;
            }

            QPushButton#defaultSettingsButton:hover {
                background-color: #354B65;
                border-color: #93C5FD;
            }

            QPushButton#dangerButton {
                background-color: #7F1D1D;
                color: #FEE2E2;
                border: 1px solid #B91C1C;
                border-radius: 6px;
                padding: 8px 12px;
                font-weight: 600;
            }

            QPushButton#dangerButton:hover {
                background-color: #991B1B;
                border-color: #F87171;
            }

            QFrame#sidebar {
                background-color: #202D3D;
                border: none;
            }

            QFrame#contentPanel {
                background-color: #14243D;
                border: none;
            }

            QFrame#separator {
                background-color: #35465B;
                border: none;
                max-height: 1px;
            }

            QPushButton#menuButton {
                background-color: transparent;
                color: #C4CDD8;
                border: none;
                border-radius: 4px;
                text-align: left;
                padding: 9px 8px;
                font-size: 13px;
            }

            QPushButton#menuButton:hover {
                background-color: #2C3B4F;
                color: #FFFFFF;
            }

            QComboBox {
                background-color: #26384F;
                color: #F1F5F9;
                border: 1px solid #405875;
                border-radius: 5px;
                padding: 7px 12px;
                min-width: 150px;
            }

            QComboBox:hover {
                border: 1px solid #60A5FA;
            }

            QComboBox QAbstractItemView {
                background-color: #26384F;
                color: #F1F5F9;
                selection-background-color: #355675;
                border: 1px solid #405875;
            }

            QScrollArea {
                border: none;
                background-color: transparent;
            }

            QScrollBar:vertical {
                background-color: #14243D;
                width: 7px;
                margin: 0;
            }

            QScrollBar::handle:vertical {
                background-color: #405875;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #6080A0;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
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

        # Distribución general: cabecera + contenido
        root_layout = QtWidgets.QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ==================================================
        # CABECERA SUPERIOR PERSONALIZADA
        # ==================================================

        top_bar = QtWidgets.QFrame()
        top_bar.setObjectName("topBar")
        top_bar.setFixedHeight(50)

        top_bar.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_StyledBackground,
            True
        )

        self.top_bar = top_bar

        # Permitir arrastrar desde la barra
        self.top_bar.installEventFilter(self)

        top_bar_layout = QtWidgets.QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(25, 10, 15, 10)
        top_bar_layout.setSpacing(15)

        # Icono de ajustes: reutiliza settings.svg del menú lateral
        settings_icon = QtWidgets.QLabel()
        settings_icon_path = (
            Path(__file__).resolve().parents[2]
            / "resources" / "ui" / "settings" / "settings.svg"
        )
        settings_icon.setPixmap(
            load_settings_svg_icon(
                settings_icon_path, color="#93C5FD"
            ).pixmap(26, 26)
        )
        settings_icon.setFixedSize(28, 28)
        settings_icon.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        # Título
        settings_title = QtWidgets.QLabel("MyTracker - Ajustes")
        settings_title.setStyleSheet("""
            color: #F1F5F9;
            font-size: 21px;
            font-weight: bold;
        """)

        self.settings_icon = settings_icon
        self.settings_title = settings_title

        # Permitir arrastrar desde el icono y el título
        settings_icon.installEventFilter(self)
        settings_title.installEventFilter(self)

        top_bar_layout.addWidget(settings_icon)
        top_bar_layout.addWidget(settings_title)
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

        # Añadir botones a la cabecera
        top_bar_layout.addWidget(minimize_button)
        top_bar_layout.addWidget(self.maximize_button)
        top_bar_layout.addWidget(close_button)

        root_layout.addWidget(top_bar)

        # ==================================================
        # ZONA INFERIOR: MENÚ + CONTENIDO
        # ==================================================

        body_widget = QtWidgets.QWidget()

        main_layout = QtWidgets.QHBoxLayout(body_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ==================================================
        # MENÚ LATERAL IZQUIERDO
        # ==================================================

        sidebar = QtWidgets.QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(300)

        sidebar_layout = QtWidgets.QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 25, 12, 20)
        sidebar_layout.setSpacing(8)

        sidebar_title = QtWidgets.QLabel("CONFIGURACIÓN")
        sidebar_title.setObjectName("sidebarTitle")

        sidebar_layout.addWidget(sidebar_title)
        sidebar_layout.addSpacing(20)

        # Apartados del menú
        self.menu_buttons = []
        self.pages = QtWidgets.QStackedWidget()

        settings_icons_dir = (Path(__file__).resolve().parents[2]
                              / "resources" / "ui" / "settings")

        menu_items = [
            ("palette.svg", "Apariencia", "#A78BFA"),
            ("languages.svg", "Idioma y región", "#60A5FA"),
            ("layout-template.svg", "Interfaz y comportamiento", "#4ADE80"),
            ("settings-2.svg", "Preferencias de módulos", "#2DD4BF"),
            ("database.svg", "Datos y privacidad", "#FBBF24"),
            ("settings.svg", "Sistema y configuración", "#93C5FD"),
            ("error-message.svg", "Errores y diagnóstico", "#FB923C"),
        ]

        for index, (icon_name, name, color) in enumerate(menu_items):

            button = QtWidgets.QPushButton(name)
            icon_path = settings_icons_dir / icon_name
            button.setIcon(load_settings_svg_icon(icon_path))
            button.setIconSize(QtCore.QSize(18, 18))
            button.setMinimumHeight(42)

            button.setObjectName("menuButton")
            button.setCursor(
                QtCore.Qt.CursorShape.PointingHandCursor
            )
            button.setCheckable(True)

            button.setStyleSheet(f"""
                QPushButton#menuButton:checked {{
                    background-color: #354B65;
                    color: #FFFFFF;
                    border-left: 4px solid {color};
                    font-weight: bold;
                }}
            """)

            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )

            sidebar_layout.addWidget(button)
            self.menu_buttons.append(button)

        sidebar_layout.addStretch()

        default_button = QtWidgets.QPushButton("Predeterminado")
        default_button.setObjectName("defaultSettingsButton")
        default_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        default_button.setMinimumHeight(40)
        default_button.clicked.connect(self.show_default_settings_placeholder)
        sidebar_layout.addWidget(default_button)

        # ==================================================
        # PANEL DERECHO
        # ==================================================

        content_panel = QtWidgets.QFrame()
        content_panel.setObjectName("contentPanel")

        content_layout = QtWidgets.QVBoxLayout(content_panel)
        content_layout.setContentsMargins(25, 25, 0, 20)
        content_layout.setSpacing(15)

        self.pages.setStyleSheet("""
            QStackedWidget {
                background-color: transparent;
            }
        """)

        content_layout.addWidget(self.pages)

        # Crear las siete páginas del nuevo menú
        self.create_theme_page()                 # 0. Apariencia
        self.create_language_page()              # 1. Idioma y región
        self.create_interface_page()             # 2. Interfaz y comportamiento
        self.create_module_preferences_page()    # 3. Preferencias de módulos
        self.create_data_page()                 # 4. Datos y privacidad
        self.create_system_page()                # 5. Sistema y configuración
        self.create_errors_page()                # 6. Errores y diagnóstico

        # Añadir menú y contenido a la zona inferior
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content_panel, 1)

        # Añadir zona inferior debajo de la cabecera
        root_layout.addWidget(body_widget, 1)

        # Mostrar Registro al abrir
        self.change_page(0)

    # ==================================================
    # REDONDEAR LAS ESQUINAS DE LA VENTANA
    # ==================================================

    def resizeEvent(self, event):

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
    # MOVER VENTANA ARRASTRANDO LA CABECERA
    # ==================================================

    def eventFilter(self, watched, event):

        # Comprobar que los elementos ya están creados
        if not hasattr(self, "settings_icon"):
            return super().eventFilter(watched, event)

        draggable_widgets = (
            self.top_bar,
            self.settings_icon,
            self.settings_title
        )

        if watched in draggable_widgets:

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
    # MAXIMIZAR / RESTAURAR VENTANA
    # ==================================================

    def toggle_maximize(self):

        if self.isMaximized():

            self.showNormal()
            self.maximize_button.set_symbol("maximize")

        else:

            self.showMaximized()
            self.maximize_button.set_symbol("restore")

    # ==================================================
    # CAMBIAR DE APARTADO
    # ==================================================

    def change_page(self, index):

        self.pages.setCurrentIndex(index)

        for i, button in enumerate(self.menu_buttons):
            button.setChecked(i == index)

    # ==================================================
    # CREAR UNA PÁGINA
    # ==================================================

    def create_page(self, title, description, title_icon=None):

        page = QtWidgets.QWidget()
        page.setStyleSheet("background-color: transparent;")

        page_layout = QtWidgets.QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 18, 0)
        page_layout.setSpacing(12)

        # Título (con icono opcional)
        page_title = QtWidgets.QLabel(title)
        page_title.setObjectName("pageTitle")

        if title_icon:
            title_row = QtWidgets.QHBoxLayout()
            title_row.setSpacing(10)
            icon_path = (
                Path(__file__).resolve().parents[2]
                / "resources" / "ui" / "settings" / title_icon
            )
            icon_color = "#FB923C" if "error" in title_icon.lower() else "#C4CDD8"
            title_icon_label = QtWidgets.QLabel()
            title_icon_label.setPixmap(
                load_settings_svg_icon(icon_path, color=icon_color).pixmap(24, 24)
            )
            title_icon_label.setFixedSize(24, 24)
            title_icon_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
            title_row.addWidget(title_icon_label)
            title_row.addWidget(page_title)
            title_row.addStretch()
            page_layout.addLayout(title_row)
        else:
            page_layout.addWidget(page_title)

        # Descripción
        page_description = QtWidgets.QLabel(description)
        page_description.setObjectName("description")
        page_description.setWordWrap(True)

        page_layout.addWidget(page_description)
        page_layout.addSpacing(10)

        # Separador
        self.add_separator(page_layout)

        # Contenedor desplazable de opciones
        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(
            QtCore.Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        scroll.setViewportMargins(0, 0, 0, 0)
        scroll.setWidget(page)

        self.pages.addWidget(scroll)

        return page_layout

    # ==================================================
    # AÑADIR UNA OPCIÓN
    # ==================================================

    def add_option(self, layout, title, description, control):

        row = QtWidgets.QWidget()
        row_layout = QtWidgets.QHBoxLayout(row)

        row_layout.setContentsMargins(0, 10, 10, 10)
        row_layout.setSpacing(34)

        # Título y descripción
        text_layout = QtWidgets.QVBoxLayout()
        text_layout.setSpacing(5)

        option_title = QtWidgets.QLabel(title)
        option_title.setObjectName("optionTitle")

        option_description = QtWidgets.QLabel(description)
        option_description.setObjectName("optionDescription")
        option_description.setWordWrap(True)

        text_layout.addWidget(option_title)
        text_layout.addWidget(option_description)

        # Control situado a la derecha
        row_layout.addLayout(text_layout, 1)
        row_layout.addWidget(
            control,
            0,
            QtCore.Qt.AlignmentFlag.AlignRight
        )

        layout.addWidget(row)

    # ==================================================
    # AÑADIR SEPARADORES
    # ==================================================

    def add_separator(self, layout):

        # Separador sólido: se pinta como fondo y no como marco de QFrame.
        # Esto evita que el estilo nativo lo recorte o lo atenúe al hacer scroll.
        separator = QtWidgets.QWidget()
        separator.setObjectName("settingsDivider")
        separator.setAttribute(
            QtCore.Qt.WidgetAttribute.WA_StyledBackground, True
        )
        separator.setFixedHeight(2)
        separator.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding,
            QtWidgets.QSizePolicy.Policy.Fixed
        )
        separator.setStyleSheet(
            "QWidget#settingsDivider {"
            " background-color: #374151;"
            " border: none;"
            "}"
        )

        layout.addWidget(separator)

    # ==================================================
    # PÁGINA 1: REGISTRO
    # ==================================================

    def create_registration_page(self):

        layout = self.create_page(
            "Registro",
            "Configura cómo MyTracker guarda y gestiona tus datos."
        )

        automatic = AnimatedSwitch()
        automatic.setChecked(True)

        self.add_option(
            layout,
            "Guardar automáticamente",
            "Guarda los cambios automáticamente.",
            automatic
        )

        interval = QtWidgets.QComboBox()
        interval.addItems([
            "Cada minuto",
            "Cada 5 minutos",
            "Cada 10 minutos",
            "Cada 30 minutos"
        ])
        interval.setCurrentText("Cada 5 minutos")

        self.add_option(
            layout,
            "Frecuencia de guardado",
            "Establece cada cuánto tiempo se guardarán los datos.",
            interval
        )

        history = QtWidgets.QComboBox()
        history.addItems([
            "30 días",
            "6 meses",
            "1 año",
            "Siempre"
        ])
        history.setCurrentText("Siempre")

        self.add_option(
            layout,
            "Conservar historial",
            "Tiempo durante el que se conservarán los registros.",
            history
        )

        layout.addStretch()

    # ==================================================
    # PÁGINA 2: TEMA Y ESTÉTICA
    # ==================================================

    def create_theme_page(self):

        layout = self.create_page(
            "Apariencia",
            "Personaliza el tema, los colores y el aspecto visual de MyTracker."
        )

        theme = QtWidgets.QComboBox()
        theme.addItems(["Oscuro", "Claro", "Sistema"])
        theme.setCurrentText("Oscuro")

        self.add_option(
            layout,
            "Tema de la aplicación",
            "Selecciona el modo de apariencia.",
            theme
        )

        color = QtWidgets.QComboBox()
        color.addItems([
            "Azul MyTracker",
            "Turquesa",
            "Morado",
            "Verde"
        ])

        self.add_option(
            layout,
            "Color de acento",
            "Selecciona el color principal de la interfaz.",
            color
        )

        animations = AnimatedSwitch()
        animations.setChecked(True)

        self.add_option(
            layout,
            "Animaciones de interfaz",
            "Activa las pequeñas animaciones de la aplicación.",
            animations
        )

        layout.addSpacing(12)
        accessibility_title = QtWidgets.QLabel("Accesibilidad")
        accessibility_title.setObjectName("pageTitle")
        layout.addWidget(accessibility_title)
        self.add_separator(layout)
        layout.addSpacing(4)

        text_size = QtWidgets.QComboBox()
        text_size.addItems(["Pequeño", "Normal", "Grande", "Muy grande"])
        text_size.setCurrentText("Normal")
        self.add_option(
            layout, "Tamaño del texto",
            "Modifica el tamaño de los textos de la aplicación.",
            text_size
        )

        contrast = AnimatedSwitch()
        self.add_option(
            layout, "Contraste elevado",
            "Aumenta el contraste entre textos y fondos.",
            contrast
        )

        tooltips = AnimatedSwitch()
        tooltips.setChecked(True)
        self.add_option(
            layout, "Ayudas contextuales",
            "Muestra información adicional al situar el cursor.",
            tooltips
        )

        layout.addStretch()

    # ==================================================
    # PÁGINA 3: ACCESIBILIDAD
    # ==================================================

    def create_accessibility_page(self):

        layout = self.create_page(
            "Accesibilidad",
            "Adapta la interfaz a tus necesidades."
        )

        text_size = QtWidgets.QComboBox()
        text_size.addItems([
            "Pequeño",
            "Normal",
            "Grande",
            "Muy grande"
        ])
        text_size.setCurrentText("Normal")

        self.add_option(
            layout,
            "Tamaño del texto",
            "Modifica el tamaño de los textos de la aplicación.",
            text_size
        )

        contrast = AnimatedSwitch()

        self.add_option(
            layout,
            "Contraste elevado",
            "Aumenta el contraste entre textos y fondos.",
            contrast
        )

        tooltips = AnimatedSwitch()
        tooltips.setChecked(True)

        self.add_option(
            layout,
            "Ayudas contextuales",
            "Muestra información adicional al situar el cursor.",
            tooltips
        )

        layout.addStretch()

    # ==================================================
    # PÁGINA 4: ERRORES
    # ==================================================

    def create_errors_page(self):

        layout = self.create_page(
            "Errores y diagnóstico",
            "Configura el registro de errores y las herramientas de diagnóstico.",
            title_icon="error-message.svg"
        )

        notifications = AnimatedSwitch()
        notifications.setChecked(True)

        self.add_option(
            layout,
            "Notificar errores",
            "Muestra un aviso cuando se produce un error.",
            notifications
        )

        reports = AnimatedSwitch()
        reports.setChecked(True)

        self.add_option(
            layout,
            "Guardar informes de errores",
            "Conserva información técnica para facilitar su diagnóstico.",
            reports
        )

        layout.addStretch()

    # ==================================================
    # PÁGINA 2: IDIOMA Y REGIÓN
    # ==================================================

    def create_language_page(self):

        layout = self.create_page(
            "Idioma y región",
            "Configura el idioma y los formatos regionales de MyTracker."
        )

        language = QtWidgets.QComboBox()
        language.addItems(["Español", "English", "Según el sistema"])
        language.setCurrentText("Español")
        self.add_option(layout, "Idioma de la aplicación",
                        "Idioma que se utilizará en los menús y textos de MyTracker.",
                        language)

        date_format = QtWidgets.QComboBox()
        date_format.addItems(["DD/MM/AAAA", "AAAA-MM-DD", "MM/DD/AAAA"])
        date_format.setCurrentText("DD/MM/AAAA")
        self.add_option(layout, "Formato de fecha",
                        "Elige cómo se mostrarán las fechas.", date_format)

        time_format = QtWidgets.QComboBox()
        time_format.addItems(["24 horas", "12 horas"])
        time_format.setCurrentText("24 horas")
        self.add_option(layout, "Formato de hora",
                        "Elige cómo se mostrarán las horas.", time_format)

        number_format = QtWidgets.QComboBox()
        number_format.addItems(["1.234,56", "1,234.56"])
        number_format.setCurrentText("1.234,56")
        self.add_option(layout, "Formato numérico",
                        "Separador decimal y de miles para los valores numéricos.",
                        number_format)

        layout.addStretch()

    # ==================================================
    # PÁGINA 3: INTERFAZ Y COMPORTAMIENTO
    # ==================================================

    def create_interface_page(self):

        layout = self.create_page(
            "Interfaz y comportamiento",
            "Define cómo se abre y se comporta la ventana principal."
        )

        startup_page = QtWidgets.QComboBox()
        startup_page.addItems(["Dashboard", "Último módulo utilizado"])
        self.add_option(layout, "Página de inicio",
                        "Selecciona qué vista se muestra al abrir MyTracker.",
                        startup_page)

        remember_window = AnimatedSwitch()
        remember_window.setChecked(True)
        self.add_option(layout, "Recordar tamaño y posición",
                        "Guarda la posición y el tamaño de la ventana al cerrar.",
                        remember_window)

        start_windows = AnimatedSwitch()
        self.add_option(layout, "Iniciar con Windows",
                        "Abre MyTracker automáticamente al iniciar sesión en Windows.",
                        start_windows)

        minimize_close = AnimatedSwitch()
        self.add_option(layout, "Minimizar al cerrar",
                        "Mantiene MyTracker en segundo plano en lugar de salir.",
                        minimize_close)

        confirm_exit = AnimatedSwitch()
        confirm_exit.setChecked(True)
        self.add_option(layout, "Confirmar al salir",
                        "Muestra una confirmación antes de cerrar la aplicación.",
                        confirm_exit)

        layout.addStretch()

    # ==================================================
    # PÁGINA 4: PREFERENCIAS DE MÓDULOS
    # ==================================================

    def create_module_preferences_page(self):

        layout = self.create_page(
            "Preferencias de módulos",
            "Personaliza las opciones generales de cada módulo."
        )

        gym_units = QtWidgets.QComboBox()
        gym_units.addItems(["kg y km", "lb y mi"])
        gym_units.setCurrentText("kg y km")
        self.add_option(layout, "Unidades de Gimnasio",
                        "Unidades predeterminadas para peso y distancia.",
                        gym_units)

        gym_rest = QtWidgets.QComboBox()
        gym_rest.addItems(["30 segundos", "60 segundos", "90 segundos", "120 segundos"])
        gym_rest.setCurrentText("60 segundos")
        self.add_option(layout, "Descanso predeterminado",
                        "Duración inicial del descanso entre series.", gym_rest)

        chart_type = QtWidgets.QComboBox()
        chart_type.addItems(["Línea", "Barras", "Área"])
        self.add_option(layout, "Gráficos predeterminados",
                        "Tipo de gráfico que se utilizará cuando corresponda.",
                        chart_type)

        show_inactive = AnimatedSwitch()
        self.add_option(layout, "Mostrar métricas inactivas",
                        "Permite mostrar también métricas que no se estén registrando.",
                        show_inactive)

        layout.addStretch()

    # ==================================================
    # PÁGINA 5: DATOS Y PRIVACIDAD
    # ==================================================

    def create_data_page(self):

        layout = self.create_page(
            "Datos y privacidad",
            "Gestiona el almacenamiento, las copias de seguridad y tus datos."
        )

        autosave = AnimatedSwitch()
        autosave.setChecked(True)
        self.add_option(layout, "Guardar automáticamente",
                        "Guarda los cambios de los registros automáticamente.",
                        autosave)

        save_interval = QtWidgets.QComboBox()
        save_interval.addItems([
            "Cada minuto", "Cada 5 minutos", "Cada 10 minutos", "Cada 30 minutos"
        ])
        save_interval.setCurrentText("Cada 5 minutos")
        self.add_option(layout, "Frecuencia de guardado",
                        "Establece cada cuánto tiempo se guardarán los datos.",
                        save_interval)

        history = QtWidgets.QComboBox()
        history.addItems(["30 días", "6 meses", "1 año", "Siempre"])
        history.setCurrentText("Siempre")
        self.add_option(layout, "Conservar historial",
                        "Tiempo durante el que se conservarán los registros.",
                        history)

        backup = AnimatedSwitch()
        self.add_option(layout, "Copias de seguridad automáticas",
                        "Activa la creación periódica de copias de seguridad.",
                        backup)

        backup_frequency = QtWidgets.QComboBox()
        backup_frequency.addItems(["Diariamente", "Semanalmente", "Mensualmente"])
        backup_frequency.setCurrentText("Semanalmente")
        self.add_option(layout, "Frecuencia de copia",
                        "Frecuencia con la que se crearán las copias automáticas.",
                        backup_frequency)

        export_button = QtWidgets.QPushButton("Exportar datos")
        export_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        export_button.setObjectName("settingsActionButton")
        self.add_option(layout, "Exportación de datos",
                        "Más adelante podrás exportar tus registros a CSV o Excel.",
                        export_button)

        restore_button = QtWidgets.QPushButton("Restaurar copia")
        restore_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        restore_button.setObjectName("settingsActionButton")
        self.add_option(layout, "Restaurar copia de seguridad",
                        "Permite recuperar los datos desde una copia guardada.",
                        restore_button)

        delete_all_button = QtWidgets.QPushButton("Eliminar todos los datos")
        delete_all_button.setObjectName("dangerButton")
        delete_all_button.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        delete_all_button.clicked.connect(self.show_delete_data_placeholder)
        self.add_option(
            layout,
            "Eliminar toda la información",
            "Elimina los registros almacenados en MyTracker. Esta acción será irreversible.",
            delete_all_button
        )

        layout.addStretch()

    # ==================================================
    # PÁGINA 6: SISTEMA Y CONFIGURACIÓN
    # ==================================================

    def create_system_page(self):

        layout = self.create_page(
            "Sistema y configuración",
            "Consulta la información de MyTracker y administra su configuración."
        )

        version_label = QtWidgets.QLabel("MyTracker — versión en desarrollo")
        version_label.setStyleSheet("color: #9CA3AF;")
        self.add_option(layout, "Versión de la aplicación",
                        "Información sobre la versión instalada.", version_label)

        export_settings = QtWidgets.QPushButton("Exportar configuración")
        export_settings.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        export_settings.setObjectName("settingsActionButton")
        self.add_option(layout, "Exportar ajustes",
                        "Guarda tus preferencias en un archivo de configuración.",
                        export_settings)

        import_settings = QtWidgets.QPushButton("Importar configuración")
        import_settings.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
        import_settings.setObjectName("settingsActionButton")
        self.add_option(layout, "Importar ajustes",
                        "Carga preferencias desde un archivo de configuración.",
                        import_settings)

        layout.addStretch()

    # ==================================================
    # ACCIONES PENDIENTES DE CONFIGURAR
    # ==================================================

    def show_default_settings_placeholder(self):
        QtWidgets.QMessageBox.information(
            self,
            "Predeterminado",
            "La restauración de todos los ajustes se configurará más adelante."
        )

    def show_delete_data_placeholder(self):
        QtWidgets.QMessageBox.warning(
            self,
            "Eliminar todos los datos",
            "La opción todavía no está conectada.\\n\\n"
            "Por seguridad, no se ha eliminado ningún dato."
        )

    # ==================================================
    # PÁGINA 5: OTRO
    # ==================================================

    def create_other_page(self):

        layout = self.create_page(
            "Otros ajustes",
            "Otras opciones generales de MyTracker."
        )

        language = QtWidgets.QComboBox()
        language.addItems([
            "Español",
            "English"
        ])

        self.add_option(
            layout,
            "Idioma",
            "Selecciona el idioma de la aplicación.",
            language
        )

        startup = AnimatedSwitch()

        self.add_option(
            layout,
            "Iniciar con Windows",
            "Abre MyTracker automáticamente al iniciar el equipo.",
            startup
        )

        layout.addStretch()