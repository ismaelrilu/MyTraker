import sys
from pathlib import Path

from PySide6 import QtWidgets, QtGui
from src.views.dashboard import Dashboard

# Directorio principal del proyecto
BASE_DIR = Path(__file__).resolve().parent

# Crear la aplicación
app = QtWidgets.QApplication(sys.argv)

# Configurar el icono
icon_path = BASE_DIR / "resources" / "icons" / "mytracker.ico"
icon = QtGui.QIcon(str(icon_path))
app.setWindowIcon(icon)

# Crear la ventana principal
window = Dashboard()
window.setWindowIcon(icon)

# Mostrar la ventana
window.show()
# Iniciar la aplicación
sys.exit(app.exec())