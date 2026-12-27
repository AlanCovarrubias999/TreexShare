import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ezshare.network.discovery import LocalDevice, LocalDiscovery


class EzShareWindow(QMainWindow):
    """Interfaz inicial de EzShare. La lógica de red se añadirá después."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("EzShare — Red local")
        self.setMinimumSize(980, 650)
        self.resize(1120, 720)
        self.build_ui()
        self.discovery = LocalDiscovery(self)
        self.discovery.devices_changed.connect(self.update_devices)
        self.discovery.status_changed.connect(self.update_discovery_status)
        self.discovery.start()

    def build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        page = QHBoxLayout(root)
        page.setContentsMargins(0, 0, 0, 0)
        page.setSpacing(0)
        page.addWidget(self.create_sidebar())

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(42, 34, 42, 28)
        content_layout.setSpacing(24)
        content_layout.addLayout(self.create_header())
        self.pages = QStackedWidget()
        self.pages.setObjectName("pageStack")
        self.pages.addWidget(self.create_home_page())
        self.pages.addWidget(self.create_transfers_page())
        self.pages.addWidget(self.create_settings_page())
        content_layout.addWidget(self.pages, 1)
        content_layout.addWidget(self.create_footer())
        page.addWidget(content, 1)

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(248)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(24, 30, 24, 26)
        layout.setSpacing(8)

        brand = QHBoxLayout()
        mark = QLabel("E")
        mark.setObjectName("brandMark")
        mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mark.setFixedSize(38, 38)
        title = QLabel("EzShare")
        title.setObjectName("brandName")
        brand.addWidget(mark)
        brand.addWidget(title)
        brand.addStretch()
        layout.addLayout(brand)
        subtitle = QLabel("Comparte sin Internet")
        subtitle.setObjectName("brandSubtitle")
        layout.addWidget(subtitle)
        layout.addSpacing(35)
        self.nav_buttons = [
            self.nav_button("⌂", "Inicio", 0),
            self.nav_button("⇄", "Transferencias", 1),
            self.nav_button("⚙", "Ajustes", 2),
        ]
        for button in self.nav_buttons:
            layout.addWidget(button)
        layout.addStretch()

        privacy = QFrame()
        privacy.setObjectName("privacyCard")
        privacy_layout = QVBoxLayout(privacy)
        privacy_layout.setContentsMargins(14, 14, 14, 14)
        privacy_layout.setSpacing(5)
        privacy_title = QLabel("Sólo en tu red")
        privacy_title.setObjectName("privacyTitle")
        privacy_description = QLabel("Tus archivos no pasan por servidores externos.")
        privacy_description.setObjectName("privacyDescription")
        privacy_description.setWordWrap(True)
        privacy_layout.addWidget(privacy_title)
        privacy_layout.addWidget(privacy_description)
        layout.addWidget(privacy)
        return sidebar

    def nav_button(self, icon, text, page_index):
        button = QPushButton(f"{icon}   {text}")
        button.setObjectName("navActive" if page_index == 0 else "navButton")
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setFixedHeight(44)
        button.clicked.connect(lambda: self.show_page(page_index))
        return button

    def create_header(self):
        header = QHBoxLayout()
        text = QVBoxLayout()
        text.setSpacing(5)
        self.heading = QLabel("Comparte en un instante")
        self.heading.setObjectName("heading")
        self.subheading = QLabel("Envía archivos de forma privada a dispositivos cercanos.")
        self.subheading.setObjectName("subheading")
        text.addWidget(self.heading)
        text.addWidget(self.subheading)
        header.addLayout(text)
        header.addStretch()
        identity = QFrame()
        identity.setObjectName("identity")
        identity_layout = QHBoxLayout(identity)
        identity_layout.setContentsMargins(12, 8, 12, 8)
        avatar = QLabel("TÚ")
        avatar.setObjectName("avatar")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(34, 34)
        name = QLabel("Este dispositivo")
        name.setObjectName("deviceName")
        identity_layout.addWidget(avatar)
        identity_layout.addWidget(name)
        header.addWidget(identity)
        return header

    def show_page(self, page_index):
        page_copy = (
            ("Comparte en un instante", "Envía archivos de forma privada a dispositivos cercanos."),
            ("Transferencias", "Revisa lo que has enviado y recibido en esta computadora."),
            ("Ajustes", "Personaliza cómo se mostrará EzShare en tu red local."),
        )
        self.pages.setCurrentIndex(page_index)
        self.heading.setText(page_copy[page_index][0])
        self.subheading.setText(page_copy[page_index][1])
        for index, button in enumerate(self.nav_buttons):
            button.setObjectName("navActive" if index == page_index else "navButton")
            button.style().unpolish(button)
            button.style().polish(button)

    def create_home_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        layout.addWidget(self.create_local_network_card())
        layout.addWidget(self.create_transfers_card())
        layout.addStretch()
        return page

    def create_local_network_card(self):
        card = QFrame()
        card.setObjectName("networkCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)
        top = QHBoxLayout()
        copy = QVBoxLayout()
        copy.setSpacing(6)
        badge = QLabel("RED LOCAL")
        badge.setObjectName("networkBadge")
        badge.setFixedWidth(100)
        title = QLabel("Dispositivos cercanos")
        title.setObjectName("cardTitle")
        description = QLabel("Conéctate a equipos que estén en la misma red Wi‑Fi.")
        description.setObjectName("cardDescription")
        copy.addWidget(badge)
        copy.addWidget(title)
        copy.addWidget(description)
        top.addLayout(copy)
        top.addStretch()
        top.addWidget(self.status_pill())
        layout.addLayout(top)

        layout.addLayout(self.create_devices_area())
        controls = QHBoxLayout()
        controls.addStretch()
        refresh = QPushButton("↻  Refrescar")
        refresh.setObjectName("primaryButton")
        refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh.setToolTip("Solicita una actualización de los equipos de tu red local.")
        refresh.clicked.connect(self.refresh_devices)
        devices = QPushButton("Ver dispositivos")
        devices.setObjectName("outlineButton")
        devices.setCursor(Qt.CursorShape.PointingHandCursor)
        devices.clicked.connect(self.open_devices_window)
        controls.addWidget(refresh)
        controls.addWidget(devices)
        layout.addLayout(controls)
        return card

    def create_devices_area(self):
        self.devices_layout = QVBoxLayout()
        self.devices_layout.setContentsMargins(0, 0, 0, 0)
        self.devices_layout.addWidget(self.create_devices_empty_state())
        return self.devices_layout

    def create_devices_empty_state(self):
        empty = QFrame()
        empty.setObjectName("emptyState")
        empty_layout = QVBoxLayout(empty)
        empty_layout.setContentsMargins(18, 26, 18, 26)
        empty_layout.setSpacing(8)
        network_icon = QLabel("⌁")
        network_icon.setObjectName("networkIcon")
        network_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_title = QLabel("No encontramos otros dispositivos EzShare")
        empty_title.setObjectName("emptyTitle")
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_text = QLabel("Abre EzShare en otro equipo de la misma red para que aparezca aquí.")
        empty_text.setObjectName("emptyText")
        empty_text.setWordWrap(True)
        empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(network_icon)
        empty_layout.addWidget(empty_title)
        empty_layout.addWidget(empty_text)
        return empty

    def status_pill(self):
        status = QFrame()
        status.setObjectName("statusPill")
        layout = QHBoxLayout(status)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(6)
        dot = QLabel("●")
        dot.setObjectName("statusDot")
        self.network_status_label = QLabel("Buscando en tu red local")
        self.network_status_label.setObjectName("statusText")
        layout.addWidget(dot)
        layout.addWidget(self.network_status_label)
        return status

    def update_discovery_status(self, message):
        self.network_status_label.setText(message)

    def refresh_devices(self):
        self.discovery.refresh()

    def update_devices(self, devices: list[LocalDevice]):
        while self.devices_layout.count():
            item = self.devices_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not devices:
            self.devices_layout.addWidget(self.create_devices_empty_state())
            return

        self.network_status_label.setText(f"{len(devices)} dispositivo(s) disponible(s)")
        for device in devices:
            self.devices_layout.addWidget(self.create_device_card(device))

    def create_device_card(self, device: LocalDevice):
        card = QFrame()
        card.setObjectName("deviceCard")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(12)
        avatar = QLabel(device.name[:1].upper())
        avatar.setObjectName("deviceAvatar")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        avatar.setFixedSize(38, 38)
        copy = QVBoxLayout()
        copy.setSpacing(2)
        name = QLabel(device.name)
        name.setObjectName("deviceCardName")
        address = QLabel(f"Red local  •  {device.address}")
        address.setObjectName("deviceAddress")
        copy.addWidget(name)
        copy.addWidget(address)
        action = QPushButton("Enviar próximamente")
        action.setObjectName("secondaryButton")
        action.setEnabled(False)
        layout.addWidget(avatar)
        layout.addLayout(copy)
        layout.addStretch()
        layout.addWidget(action)
        return card

    def create_transfers_card(self):
        card = QFrame()
        card.setObjectName("transfersCard")
        layout = QHBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)
        icon = QLabel("↗")
        icon.setObjectName("transferIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(44, 44)
        copy = QVBoxLayout()
        copy.setSpacing(3)
        title = QLabel("Tus transferencias aparecerán aquí")
        title.setObjectName("transferTitle")
        description = QLabel("El historial se guardará sólo en este equipo.")
        description.setObjectName("transferDescription")
        copy.addWidget(title)
        copy.addWidget(description)
        layout.addWidget(icon)
        layout.addLayout(copy)
        layout.addStretch()
        action = QPushButton("Ver historial")
        action.setObjectName("secondaryButton")
        action.setEnabled(False)
        layout.addWidget(action)
        return card

    def create_transfers_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)

        filters = QFrame()
        filters.setObjectName("filterBar")
        filter_layout = QHBoxLayout(filters)
        filter_layout.setContentsMargins(12, 10, 12, 10)
        filter_layout.setSpacing(8)
        for title, active in (("Todo", True), ("Enviados", False), ("Recibidos", False)):
            chip = QPushButton(title)
            chip.setObjectName("filterActive" if active else "filterChip")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            filter_layout.addWidget(chip)
        filter_layout.addStretch()
        filter_hint = QLabel("Sin actividad reciente")
        filter_hint.setObjectName("filterHint")
        filter_layout.addWidget(filter_hint)
        layout.addWidget(filters)

        empty = QFrame()
        empty.setObjectName("transferEmpty")
        empty_layout = QVBoxLayout(empty)
        empty_layout.setContentsMargins(30, 48, 30, 48)
        empty_layout.setSpacing(9)
        icon = QLabel("⇄")
        icon.setObjectName("transferEmptyIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title = QLabel("Tu historial está tranquilo")
        title.setObjectName("emptyTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description = QLabel("Las transferencias entre equipos de tu red aparecerán aquí cuando estén disponibles.")
        description.setObjectName("emptyText")
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(icon)
        empty_layout.addWidget(title)
        empty_layout.addWidget(description)
        layout.addWidget(empty)

        preview = QFrame()
        preview.setObjectName("historyPreview")
        preview_layout = QHBoxLayout(preview)
        preview_layout.setContentsMargins(18, 15, 18, 15)
        preview_title = QLabel("Próximamente: detalles, progreso y archivos recientes")
        preview_title.setObjectName("previewText")
        preview_layout.addWidget(preview_title)
        preview_layout.addStretch()
        preview_layout.addWidget(QLabel("0 transferencias"))
        layout.addWidget(preview)
        layout.addStretch()
        return page

    def create_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        layout.addWidget(self.settings_section(
            "Este dispositivo",
            "Así se identificará tu computadora ante otros equipos en la misma red.",
            [("Nombre visible", "Este dispositivo"), ("Visibilidad", "Visible sólo en la red local")],
        ))
        layout.addWidget(self.settings_section(
            "Privacidad",
            "Las opciones se activarán cuando añadamos la conexión local.",
            [("Solicitar confirmación", "Antes de recibir un archivo"), ("Guardar historial", "Sólo en este equipo")],
            toggles=True,
        ))
        layout.addWidget(self.settings_section(
            "Acerca de EzShare",
            "Diseñado para compartir de forma directa, privada y sin nube.",
            [("Versión", "Beta 0.1"), ("Estado", "Interfaz en preparación")],
        ))
        layout.addStretch()
        return page

    def settings_section(self, title, description, rows, toggles=False):
        section = QFrame()
        section.setObjectName("settingsCard")
        layout = QVBoxLayout(section)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(10)
        heading = QLabel(title)
        heading.setObjectName("settingsTitle")
        caption = QLabel(description)
        caption.setObjectName("settingsDescription")
        caption.setWordWrap(True)
        layout.addWidget(heading)
        layout.addWidget(caption)
        for label, value in rows:
            row = QFrame()
            row.setObjectName("settingsRow")
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 11, 0, 0)
            row_layout.setSpacing(12)
            key = QLabel(label)
            key.setObjectName("settingKey")
            row_layout.addWidget(key)
            row_layout.addStretch()
            if toggles:
                control = QCheckBox(value)
                control.setObjectName("settingToggle")
                control.setChecked(True)
                control.setEnabled(False)
            else:
                control = QLabel(value)
                control.setObjectName("settingValue")
            row_layout.addWidget(control)
            layout.addWidget(row)
        return section

    def open_devices_window(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Dispositivos en tu red")
        dialog.setMinimumSize(620, 420)
        dialog.setObjectName("devicesDialog")
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(30, 28, 30, 26)
        layout.setSpacing(15)
        title = QLabel("Dispositivos locales")
        title.setObjectName("dialogTitle")
        description = QLabel("Aquí aparecerán los equipos compatibles conectados a la misma red Wi‑Fi.")
        description.setObjectName("dialogDescription")
        description.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(description)
        devices = self.discovery.devices()
        if devices:
            for device in devices:
                layout.addWidget(self.create_device_card(device))
            layout.addStretch()
        else:
            placeholder = QFrame()
            placeholder.setObjectName("dialogEmpty")
            placeholder_layout = QVBoxLayout(placeholder)
            placeholder_layout.setContentsMargins(20, 38, 20, 38)
            icon = QLabel("⌁")
            icon.setObjectName("networkIcon")
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            message = QLabel("Aún no hay otros equipos EzShare")
            message.setObjectName("emptyTitle")
            message.setAlignment(Qt.AlignmentFlag.AlignCenter)
            detail = QLabel("Abre EzShare en otro equipo de la misma red para comprobar el descubrimiento local.")
            detail.setObjectName("emptyText")
            detail.setWordWrap(True)
            detail.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder_layout.addWidget(icon)
            placeholder_layout.addWidget(message)
            placeholder_layout.addWidget(detail)
            layout.addWidget(placeholder, 1)
        close = QPushButton("Cerrar")
        close.setObjectName("primaryButton")
        close.setCursor(Qt.CursorShape.PointingHandCursor)
        close.clicked.connect(dialog.accept)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(close)
        layout.addLayout(buttons)
        dialog.exec()

    def closeEvent(self, event):
        self.discovery.stop()
        super().closeEvent(event)

    def create_footer(self):
        footer = QLabel("EzShare beta  •  Transferencias privadas dentro de tu red local")
        footer.setObjectName("footer")
        return footer


def apply_theme(app):
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor("#f6f7fb"))
    palette.setColor(QPalette.ColorRole.WindowText, QColor("#14213d"))
    app.setPalette(palette)
    app.setStyleSheet("""
        QWidget#root { background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1, stop: 0 #e8f7ff, stop: 0.46 #f7fcff, stop: 1 #e4f6f1); color: #12375b; }
        QFrame#sidebar { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #057cc7, stop: 0.48 #056bab, stop: 1 #03477e); }
        QLabel#brandName { color: white; font-size: 21px; font-weight: 700; }
        QLabel#brandMark { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #d9fbff, stop: 0.38 #53ddf1, stop: 1 #159dcf); border: 1px solid #d8ffff; border-radius: 12px; color: #075481; font-size: 21px; font-weight: 800; }
        QLabel#brandSubtitle { color: #beeaff; font-size: 11px; padding-left: 2px; }
        QPushButton#navButton, QPushButton#navActive { border: 1px solid transparent; border-radius: 11px; color: #d7f3ff; font-size: 14px; font-weight: 600; padding-left: 14px; text-align: left; }
        QPushButton#navButton:hover { background: rgba(225, 252, 255, 0.16); border-color: rgba(230, 255, 255, 0.24); color: white; }
        QPushButton#navActive { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 rgba(233, 255, 255, 0.38), stop: 1 rgba(160, 238, 255, 0.23)); border-color: rgba(230, 255, 255, 0.48); color: white; }
        QFrame#privacyCard { background: rgba(3, 53, 101, 0.34); border: 1px solid rgba(196, 248, 255, 0.25); border-radius: 14px; }
        QLabel#privacyTitle { color: #f0feff; font-weight: 700; }
        QLabel#privacyDescription { color: #b5e9ff; font-size: 11px; }
        QLabel#heading { font-size: 28px; font-weight: 750; color: #0b4778; }
        QLabel#subheading, QLabel#cardDescription { color: #52718d; font-size: 13px; }
        QFrame#identity { background: rgba(255, 255, 255, 0.72); border: 1px solid #cceafa; border-radius: 13px; }
        QLabel#avatar { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #e3ffff, stop: 1 #8de5f2); border: 1px solid #b7f5fb; border-radius: 17px; color: #08719d; font-size: 10px; font-weight: 800; }
        QLabel#deviceName { color: #20516f; font-weight: 600; padding-right: 4px; }
        QFrame#networkCard { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 rgba(255, 255, 255, 0.96), stop: 1 rgba(234, 249, 255, 0.94)); border: 1px solid #c7eafa; border-radius: 20px; }
        QLabel#networkBadge { background: #d8f8ff; border: 1px solid #b4edf8; border-radius: 7px; color: #08749f; font-size: 10px; font-weight: 800; padding: 5px 8px; }
        QLabel#cardTitle { color: #0c4f7f; font-size: 21px; font-weight: 750; }
        QFrame#statusPill { background: #e4fff1; border: 1px solid #b8f1d4; border-radius: 14px; }
        QLabel#statusDot { color: #16ba70; font-size: 11px; }
        QLabel#statusText { color: #0d8950; font-size: 11px; font-weight: 700; }
        QFrame#emptyState { background: rgba(255, 255, 255, 0.62); border: 1px dashed #a8dced; border-radius: 15px; }
        QLabel#networkIcon { color: #16aee0; font-size: 34px; font-weight: 700; }
        QLabel#emptyTitle { color: #175a82; font-size: 15px; font-weight: 700; }
        QLabel#emptyText { color: #66829a; font-size: 12px; }
        QFrame#deviceCard { background: rgba(255, 255, 255, 0.78); border: 1px solid #c7eaf5; border-radius: 13px; }
        QLabel#deviceAvatar { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #ddfbff, stop: 1 #91e5f4); border: 1px solid #b3edf7; border-radius: 19px; color: #0a729b; font-size: 15px; font-weight: 800; }
        QLabel#deviceCardName { color: #15577c; font-size: 14px; font-weight: 750; }
        QLabel#deviceAddress { color: #6c899d; font-size: 11px; }
        QPushButton#primaryButton { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #48d7f4, stop: 0.45 #19b6e2, stop: 1 #078ac5); border: 1px solid #057fb6; border-radius: 11px; color: white; font-weight: 700; padding: 11px 18px; }
        QPushButton#primaryButton:hover { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #6ae7fa, stop: 1 #0e9ed5); }
        QPushButton#outlineButton { background: rgba(255, 255, 255, 0.72); border: 1px solid #9dd9ed; border-radius: 11px; color: #16749d; font-weight: 700; padding: 11px 16px; }
        QPushButton#outlineButton:hover { background: #e5f8ff; border-color: #66c8e6; }
        QFrame#transfersCard { background: rgba(255, 255, 255, 0.76); border: 1px solid #cbe9f5; border-radius: 16px; }
        QLabel#transferIcon { background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, stop: 0 #ddfff1, stop: 1 #a7f0ce); border: 1px solid #b4ecd5; border-radius: 13px; color: #15945a; font-size: 25px; font-weight: 700; }
        QLabel#transferTitle { color: #18597f; font-size: 14px; font-weight: 700; }
        QLabel#transferDescription, QLabel#footer { color: #668298; font-size: 12px; }
        QPushButton#secondaryButton { background: #eaf7fb; border: 1px solid #c9e6f0; border-radius: 9px; color: #7b98a9; font-weight: 600; padding: 9px 14px; }
        QFrame#filterBar { background: rgba(255, 255, 255, 0.68); border: 1px solid #cbe9f5; border-radius: 14px; }
        QPushButton#filterChip, QPushButton#filterActive { border-radius: 8px; font-size: 12px; font-weight: 700; padding: 7px 13px; }
        QPushButton#filterChip { background: transparent; border: 0; color: #67849a; }
        QPushButton#filterChip:hover { background: #e5f7fc; color: #0d729e; }
        QPushButton#filterActive { background: #d8f7ff; border: 1px solid #b9e9f5; color: #0876a2; }
        QLabel#filterHint { color: #7f9aae; font-size: 12px; }
        QFrame#transferEmpty { background: rgba(255, 255, 255, 0.72); border: 1px dashed #aadbea; border-radius: 17px; }
        QLabel#transferEmptyIcon { color: #17a8d8; font-size: 36px; font-weight: 700; }
        QFrame#historyPreview { background: rgba(222, 248, 255, 0.54); border: 1px solid #c6e9f3; border-radius: 12px; color: #7896a7; }
        QLabel#previewText { color: #3b7290; font-size: 12px; font-weight: 600; }
        QFrame#settingsCard { background: rgba(255, 255, 255, 0.78); border: 1px solid #c9e8f4; border-radius: 16px; }
        QLabel#settingsTitle { color: #15557c; font-size: 16px; font-weight: 750; }
        QLabel#settingsDescription { color: #6b879b; font-size: 12px; }
        QFrame#settingsRow { border-top: 1px solid #e1f1f6; }
        QLabel#settingKey { color: #285d7a; font-size: 13px; font-weight: 650; }
        QLabel#settingValue { color: #6d899d; font-size: 12px; }
        QCheckBox#settingToggle { color: #6d899d; font-size: 12px; }
        QCheckBox#settingToggle::indicator { width: 30px; height: 17px; border-radius: 8px; background: #c7dce5; }
        QCheckBox#settingToggle::indicator:checked { background: #62d7b2; }
        QDialog#devicesDialog { background: #f0fbff; }
        QLabel#dialogTitle { color: #10537d; font-size: 22px; font-weight: 750; }
        QLabel#dialogDescription { color: #628097; font-size: 13px; }
        QFrame#dialogEmpty { background: white; border: 1px dashed #aadbea; border-radius: 16px; }
    """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    apply_theme(app)
    window = EzShareWindow()
    window.show()
    sys.exit(app.exec())
