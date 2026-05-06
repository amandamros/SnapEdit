import sys
import dbus
import dbus.mainloop.glib
import os
import time
import signal
from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QWidget, QLabel, QFileDialog, QScrollArea, 
                             QColorDialog, QInputDialog, QButtonGroup, QToolTip)
from PySide6.QtGui import QPixmap, QPainter, QPen, QColor, QImage, QFont, QPalette
from PySide6.QtCore import Qt, QPoint, QTimer, QRect
from gi.repository import GLib
from urllib.parse import unquote

# --- CLASSE PARA GERENCIAR OBJETOS DE DESENHO (CAMADAS) ---
class DrawingObject:
    def __init__(self, mode, p1, p2=None, color=Qt.red, text="", width=4):
        self.mode = mode
        self.p1 = p1
        self.p2 = p2
        self.color = color
        self.text = text
        self.width = width

    def draw(self, painter):
        painter.setPen(QPen(self.color, self.width, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if self.mode == "quadrado":
            painter.drawRect(QRect(self.p1, self.p2).normalized())
        elif self.mode == "circulo":
            painter.drawEllipse(QRect(self.p1, self.p2).normalized())
        elif self.mode == "texto":
            painter.setFont(QFont("Arial", 20, QFont.Bold))
            painter.drawText(self.p1, self.text)

# --- ÁREA DE EDIÇÃO (CANVAS) ---
class EditorArea(QLabel):
    def __init__(self):
        super().__init__()
        self.base_pixmap = None
        self.objects = []
        self.current_obj = None
        self.mode = "quadrado"
        self.pen_color = QColor(255, 0, 0)
        
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background-color: #1a1a1a;")
        self.setText("📸 Clique em 'Nova Captura' para começar")
        
        # Configurações para evitar flicker em monitores de 165Hz
        self.setAttribute(Qt.WA_PaintOnScreen, False)
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)

    def set_image(self, uri):
        path = unquote(uri).replace('file://', '')
        img = QImage(path)
        if not img.isNull():
            self.base_pixmap = QPixmap.fromImage(img)
            self.objects = []
            self.render_all()
            self.setFixedSize(self.base_pixmap.size())
            self.setText("")
        else:
            print("Erro ao carregar imagem.")

    def render_all(self):
        if not self.base_pixmap: return
        
        # Double buffering manual para estabilidade
        temp = self.base_pixmap.copy()
        painter = QPainter(temp)
        painter.setRenderHint(QPainter.Antialiasing)
        
        for obj in self.objects:
            obj.draw(painter)
            
        if self.current_obj:
            self.current_obj.draw(painter)
            
        painter.end()
        self.setPixmap(temp)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.base_pixmap:
            pos = event.position().toPoint()
            if self.mode == "texto":
                text, ok = QInputDialog.getText(self, "Inserir Texto", "O que deseja escrever?")
                if ok and text:
                    self.objects.append(DrawingObject("texto", pos, color=self.pen_color, text=text))
            elif self.mode in ["quadrado", "circulo"]:
                self.current_obj = DrawingObject(self.mode, pos, pos, color=self.pen_color)
            self.render_all()

    def mouseMoveEvent(self, event):
        if (event.buttons() & Qt.LeftButton) and self.current_obj:
            self.current_obj.p2 = event.position().toPoint()
            self.render_all()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.current_obj:
            self.objects.append(self.current_obj)
            self.current_obj = None
            self.render_all()

    def undo(self):
        if self.objects:
            self.objects.pop()
            self.render_all()

    def clear_all(self):
        self.objects = []
        self.render_all()

# --- JANELA PRINCIPAL ---
class ScreenShotApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Correção agressiva para transparência e piscadeira inicial
        self.setAttribute(Qt.WA_OpaquePaintEvent, True)
        self.setAttribute(Qt.WA_TranslucentBackground, False)
        self.setAutoFillBackground(True)
        
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor("#2b2b2b"))
        self.setPalette(palette)
        
        self.setObjectName("meu_print_app")
        self.setWindowTitle("Ubuntu Print Editor Pro")
        self.resize(1000, 800)
        
        dbus.mainloop.glib.DBusGMainLoop(set_as_default=True)
        self.bus = dbus.SessionBus()
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Toolbar Superior (Ações Minimalistas com Legenda)
        t1 = QHBoxLayout()
        
        btn_cap = QPushButton("📸")
        btn_cap.setToolTip("Nova Captura")
        btn_cap.clicked.connect(self.start_capture_flow)
        
        btn_undo = QPushButton("↩️")
        btn_undo.setToolTip("Desfazer (Ctrl+Z)")
        btn_undo.clicked.connect(lambda: self.editor.undo())
        
        btn_clear = QPushButton("🗑️")
        btn_clear.setToolTip("Limpar Tudo")
        btn_clear.clicked.connect(lambda: self.editor.clear_all())

        btn_save = QPushButton("💾")
        btn_save.setToolTip("Salvar Imagem")
        btn_save.clicked.connect(self.save_image)

        t1.addWidget(btn_cap)
        t1.addWidget(btn_undo)
        t1.addWidget(btn_clear)
        t1.addStretch()
        t1.addWidget(btn_save)

        # Toolbar Inferior (Ferramentas)
        t2 = QHBoxLayout()
        self.group = QButtonGroup(self)
        
        tools = [
            ("⬜", "Desenhar Quadrado", "quadrado"),
            ("⭕", "Desenhar Círculo", "circulo"),
            ("A", "Inserir Texto", "texto")
        ]

        for icon, tip, mode in tools:
            b = QPushButton(icon)
            b.setCheckable(True)
            b.setToolTip(tip)
            b.setFixedWidth(50)
            if mode == "quadrado": b.setChecked(True)
            b.clicked.connect(lambda ch, m=mode: self.set_editor_mode(m))
            t2.addWidget(b)
            self.group.addButton(b)
        
        btn_color = QPushButton("🎨")
        btn_color.setToolTip("Escolher Cor")
        btn_color.setFixedWidth(50)
        btn_color.clicked.connect(self.change_color)
        t2.addWidget(btn_color)
        t2.addStretch()

        scroll = QScrollArea()
        self.editor = EditorArea()
        scroll.setWidget(self.editor)
        scroll.setWidgetResizable(True)

        layout.addLayout(t1)
        layout.addLayout(t2)
        layout.addWidget(scroll)

    def set_editor_mode(self, mode):
        self.editor.mode = mode

    def change_color(self):
        c = QColorDialog.getColor(self.editor.pen_color, self, "Escolher Cor")
        if c.isValid(): self.editor.pen_color = c

    def start_capture_flow(self):
        self.showMinimized()
        QTimer.singleShot(700, self.take_screenshot)

    def take_screenshot(self):
        try:
            proxy = self.bus.get_object('org.freedesktop.portal.Desktop', '/org/freedesktop/portal/desktop')
            iface = dbus.Interface(proxy, dbus_interface='org.freedesktop.portal.Screenshot')
            token = f"print_{int(time.time())}"
            path = iface.Screenshot("", {'handle_token': token, 'interactive': True})
            self.bus.add_signal_receiver(self.on_portal_response, path=path)
        except Exception as e:
            print(f"Erro no DBus: {e}")
            self.activate_window()

    def on_portal_response(self, code, res):
        # Aguarda o sistema terminar a animação de screenshot antes de voltar
        QTimer.singleShot(400, self.activate_window)
        
        if code == 0:
            uri = res.get('uri')
            GLib.idle_add(self.editor.set_image, uri)

    def activate_window(self):
        """Força a restauração para evitar que o app fique 'preso' minimizado no Wayland"""
        if self.isMinimized():
            self.showNormal()
        self.activateWindow()
        self.raise_()

    def save_image(self):
        if self.editor.base_pixmap:
            # Salva o conteúdo atual da EditorArea (incluindo desenhos)
            p, _ = QFileDialog.getSaveFileName(self, "Salvar Edição", "", "PNG (*.png)")
            if p:
                self.editor.pixmap().save(p)

if __name__ == "__main__":
    # Força estabilidade gráfica antes de iniciar o app
    os.environ["QT_XCB_GL_INTEGRATION"] = "none"
    os.environ["QT_X11_NO_MITSHM"] = "1"
    
    app = QApplication(sys.argv)
    
    app.setStyleSheet("""
        QMainWindow { background-color: #2b2b2b; }
        QPushButton { 
            background-color: #3c3c3c; color: white; 
            border-radius: 6px; padding: 8px; font-size: 16px; 
        }
        QPushButton:hover { background-color: #505050; }
        QPushButton:checked { background-color: #0078d4; border: 1px solid white; }
        QToolTip { 
            background-color: #111; color: white; 
            border: 1px solid #555; padding: 4px; 
        }
    """)
    
    app.setDesktopFileName("meu_print_app")
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    
    window = ScreenShotApp()
    window.show()
    
    # Truque final contra transparência: força um redesenho logo após abrir
    QTimer.singleShot(150, window.repaint)
    
    sys.exit(app.exec())
