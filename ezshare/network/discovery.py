"""Descubrimiento de instancias EzShare dentro de la red local.

El protocolo usa anuncios UDP broadcast. No abre puertos TCP ni transmite
archivos: sólo comparte un identificador y un nombre visible del equipo.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import socket
from threading import Event, Lock, Thread
import time
from typing import Final
import uuid

from PySide6.QtCore import QObject, QTimer, Signal


DISCOVERY_PORT: Final = 48900
PROTOCOL: Final = "ezshare/discovery/1"
ANNOUNCE_INTERVAL_MS: Final = 3_000
DEVICE_TTL_SECONDS: Final = 10
MAX_PACKET_BYTES: Final = 4_096


@dataclass(frozen=True, slots=True)
class LocalDevice:
    """Una instancia EzShare anunciada en la misma subred."""

    device_id: str
    name: str
    address: str
    last_seen: float


class LocalDiscovery(QObject):
    """Anuncia el equipo y mantiene una lista de pares EzShare cercanos."""

    devices_changed = Signal(object)
    status_changed = Signal(str)

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self.local_name = socket.gethostname() or "Este dispositivo"
        fingerprint = f"{self.local_name}:{uuid.getnode()}".encode("utf-8")
        self.device_id = sha256(fingerprint).hexdigest()[:24]
        self._devices: dict[str, LocalDevice] = {}
        self._devices_lock = Lock()
        self._stop_event = Event()
        self._socket: socket.socket | None = None
        self._listener: Thread | None = None

        self._announce_timer = QTimer(self)
        self._announce_timer.setInterval(ANNOUNCE_INTERVAL_MS)
        self._announce_timer.timeout.connect(self.announce)
        self._cleanup_timer = QTimer(self)
        self._cleanup_timer.setInterval(ANNOUNCE_INTERVAL_MS)
        self._cleanup_timer.timeout.connect(self._remove_stale_devices)

    def start(self) -> None:
        """Inicia la escucha y los anuncios periódicos."""
        if self._listener and self._listener.is_alive():
            return

        try:
            self._socket = self._create_socket()
        except OSError as error:
            self.status_changed.emit(f"No se pudo iniciar la red local: {error}")
            return

        self._stop_event.clear()
        self._listener = Thread(target=self._listen, name="ezshare-discovery", daemon=True)
        self._listener.start()
        self._announce_timer.start()
        self._cleanup_timer.start()
        self.announce()
        self.status_changed.emit("Buscando dispositivos EzShare en tu red local")

    def stop(self) -> None:
        """Detiene la red local y libera el puerto UDP."""
        self._announce_timer.stop()
        self._cleanup_timer.stop()
        self._stop_event.set()
        if self._socket:
            self._socket.close()
            self._socket = None
        if self._listener:
            self._listener.join(timeout=1)
            self._listener = None

    def announce(self, target: tuple[str, int] | None = None) -> None:
        """Envía una presencia mínima; por defecto, por broadcast."""
        self._send_message("announce", target or ("255.255.255.255", DISCOVERY_PORT))

    def refresh(self) -> None:
        """Solicita respuestas inmediatas a los pares de la subred."""
        self._remove_stale_devices()
        self.status_changed.emit("Actualizando dispositivos locales")
        self._send_message("probe", ("255.255.255.255", DISCOVERY_PORT))

    def _send_message(self, message_type: str, target: tuple[str, int]) -> None:
        if not self._socket:
            return
        payload = json.dumps(
            {"protocol": PROTOCOL, "type": message_type, "id": self.device_id, "name": self.local_name},
            separators=(",", ":"),
        ).encode("utf-8")
        try:
            self._socket.sendto(payload, target)
        except OSError:
            # Las redes administradas pueden bloquear broadcast; la interfaz sigue operativa.
            self.status_changed.emit("La red actual bloquea anuncios locales")

    def devices(self) -> list[LocalDevice]:
        with self._devices_lock:
            return sorted(self._devices.values(), key=lambda device: device.name.casefold())

    def _create_socket(self) -> socket.socket:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        udp_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        udp_socket.bind(("", DISCOVERY_PORT))
        udp_socket.settimeout(0.5)
        return udp_socket

    def _listen(self) -> None:
        while not self._stop_event.is_set():
            if not self._socket:
                return
            try:
                packet, sender = self._socket.recvfrom(MAX_PACKET_BYTES)
            except TimeoutError:
                continue
            except OSError:
                return
            self._handle_packet(packet, sender)

    def _handle_packet(self, packet: bytes, sender: tuple[str, int]) -> None:
        try:
            payload = json.loads(packet.decode("utf-8"))
            device_id = payload["id"]
            name = payload["name"]
            message_type = payload.get("type", "announce")
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError):
            return

        if (
            payload.get("protocol") != PROTOCOL
            or not isinstance(device_id, str)
            or not isinstance(name, str)
            or message_type not in {"announce", "probe"}
            or device_id == self.device_id
            or not device_id
        ):
            return

        clean_name = " ".join(name.split())[:64] or "Dispositivo sin nombre"
        device = LocalDevice(device_id=device_id[:64], name=clean_name, address=sender[0], last_seen=time.monotonic())
        with self._devices_lock:
            previous = self._devices.get(device.device_id)
            self._devices[device.device_id] = device
        if previous is None or (previous.name, previous.address) != (device.name, device.address):
            self.devices_changed.emit(self.devices())
        if message_type == "probe":
            # Una respuesta unicast evita depender de que el broadcast de vuelta
            # atraviese el firewall o el punto de acceso del receptor.
            self.announce(sender)

    def _remove_stale_devices(self) -> None:
        threshold = time.monotonic() - DEVICE_TTL_SECONDS
        with self._devices_lock:
            stale_ids = [device_id for device_id, device in self._devices.items() if device.last_seen < threshold]
            for device_id in stale_ids:
                del self._devices[device_id]
        if stale_ids:
            self.devices_changed.emit(self.devices())
