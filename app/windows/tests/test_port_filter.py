"""Windows offline regression tests for serial-port candidates and defaults."""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

APP_ROOT = Path(__file__).resolve().parents[2]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from PySide6.QtWidgets import QApplication

from episode1_app.backend import DemoBackend
from episode1_app.widgets import PortComboBox
from episode1_app.window import MainWindow


def serial_port(device: str, description: str, hwid: str = "") -> SimpleNamespace:
    """Minimal pyserial ListPortInfo stand-in."""
    return SimpleNamespace(device=device, description=description, hwid=hwid)


BLUETOOTH_PORTS = [
    serial_port(
        "COM3",
        "蓝牙链接上的标准串行 (COM3)",
        "BTHENUM\\{00001101-0000-1000-8000-00805F9B34FB}_LOCALMFG&0000"
        "\\9&2654FEA&0&000000000000_00000000",
    ),
    serial_port(
        "COM4",
        "蓝牙链接上的标准串行 (COM4)",
        "BTHENUM\\{00001101-0000-1000-8000-00805F9B34FB}_VID&000102B0_PID&0000"
        "\\9&2654FEA&0&407218BFEDDA_C00000000",
    ),
]
CH340_PORT = serial_port(
    "COM7",
    "USB-SERIAL CH340 (COM7)",
    "USB VID:PID=1A86:7523 SER=5A7C012345678901",
)
USB_SERIAL = ("COM7", "USB-SERIAL CH340 (COM7)")


class SerialPortFilterTests(unittest.TestCase):
    def enumerate_ports(self, ports: list[SimpleNamespace]) -> list[tuple[str, str]]:
        with mock.patch("serial.tools.list_ports.comports", return_value=ports):
            return MainWindow._serial_ports()

    def test_localized_windows_bluetooth_ports_are_excluded(self) -> None:
        self.assertEqual(self.enumerate_ports(BLUETOOTH_PORTS), [])

    def test_bluetooth_hwid_detection_is_case_insensitive(self) -> None:
        port = serial_port("COM5", "Standard Serial Port", "bthenum\\{example}")
        self.assertEqual(self.enumerate_ports([port]), [])

    def test_bluetooth_description_fallback_is_localized(self) -> None:
        ports = [
            serial_port("COM5", "Standard Serial over Bluetooth link (COM5)"),
            serial_port("COM6", "蓝牙链接上的标准串行 (COM6)"),
        ]
        self.assertEqual(self.enumerate_ports(ports), [])

    def test_genuine_ch340_port_is_kept_unchanged(self) -> None:
        self.assertEqual(self.enumerate_ports([CH340_PORT]), [USB_SERIAL])

    def test_ch340_is_kept_when_bluetooth_ports_are_also_present(self) -> None:
        self.assertEqual(
            self.enumerate_ports([*BLUETOOTH_PORTS, CH340_PORT]),
            [USB_SERIAL],
        )

    def test_non_windows_style_device_names_are_ignored(self) -> None:
        port = serial_port("ttyS0", "ttyS0")
        self.assertEqual(self.enumerate_ports([port]), [])


class DummyPortWindow:
    def __init__(self, devices: list[tuple[str, str]]) -> None:
        self.port = PortComboBox()
        self.port.setEditable(True)
        self._devices = list(devices)

    def _serial_ports(self) -> list[tuple[str, str]]:
        return list(self._devices)


class PortSelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.windows: list[DummyPortWindow] = []

    def tearDown(self) -> None:
        for window in self.windows:
            window.port.deleteLater()
        self.app.processEvents()

    def dummy(self, devices: list[tuple[str, str]]) -> DummyPortWindow:
        window = DummyPortWindow(devices)
        self.windows.append(window)
        return window

    @staticmethod
    def items(combo: PortComboBox) -> list[str]:
        return [combo.itemText(index) for index in range(combo.count())]

    def test_no_devices_lists_only_demo_and_discards_stale_com(self) -> None:
        window = self.dummy([])
        MainWindow._refresh_ports(window, "COM3")
        self.assertEqual(self.items(window.port), ["DEMO"])
        self.assertEqual(window.port.currentText(), "DEMO")
        self.assertEqual(window.port.findText("COM3"), -1)

    def test_saved_demo_is_not_replaced_by_a_real_port(self) -> None:
        window = self.dummy([USB_SERIAL])
        MainWindow._refresh_ports(window, "DEMO")
        self.assertEqual(self.items(window.port), ["DEMO", "COM7"])
        self.assertEqual(window.port.currentText(), "DEMO")

    def test_real_ch340_is_listed_and_remains_selectable(self) -> None:
        window = self.dummy([USB_SERIAL])
        MainWindow._refresh_ports(window, "COM7")
        self.assertEqual(self.items(window.port), ["DEMO", "COM7"])
        self.assertEqual(window.port.currentText(), "COM7")
        self.assertIn("USB-SERIAL CH340 (COM7)", window.port.itemData(1, 3))

    def test_saved_port_case_maps_to_enumerated_spelling(self) -> None:
        window = self.dummy([USB_SERIAL])
        MainWindow._refresh_ports(window, "com7")
        self.assertEqual(window.port.currentText(), "COM7")

    def test_unavailable_saved_com_falls_back_to_demo(self) -> None:
        window = self.dummy([USB_SERIAL])
        MainWindow._refresh_ports(window, "COM3")
        self.assertEqual(self.items(window.port), ["DEMO", "COM7"])
        self.assertEqual(window.port.currentText(), "DEMO")

    def test_popup_refresh_keeps_valid_port_then_falls_back_when_removed(self) -> None:
        window = self.dummy([USB_SERIAL])
        MainWindow._refresh_ports(window, "COM7")
        MainWindow._refresh_ports(window)
        self.assertEqual(window.port.currentText(), "COM7")

        window._devices = []
        MainWindow._refresh_ports(window)
        self.assertEqual(self.items(window.port), ["DEMO"])
        self.assertEqual(window.port.currentText(), "DEMO")


class MemorySettings:
    def __init__(self, values: dict[str, object]) -> None:
        self.values = dict(values)

    def value(self, key: str, default: object = None) -> object:
        return self.values.get(key, default)

    def setValue(self, key: str, value: object) -> None:  # noqa: N802
        self.values[key] = value


class StartupDefaultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def make_window(
        self,
        *,
        saved_port: str,
        ports: list[SimpleNamespace],
    ) -> tuple[MainWindow, MemorySettings]:
        settings = MemorySettings(
            {"language": "zh", "theme": "light", "last_port": saved_port}
        )
        with (
            mock.patch("episode1_app.window.QSettings", return_value=settings),
            mock.patch("serial.tools.list_ports.comports", return_value=ports),
        ):
            window = MainWindow(demo=True)
        self.addCleanup(self.dispose_window, window)
        return window, settings

    def dispose_window(self, window: MainWindow) -> None:
        window.close()
        self.app.processEvents()
        window.deleteLater()
        self.app.processEvents()

    def test_no_adapter_only_lists_demo_and_starts_demo_backend(self) -> None:
        window, _settings = self.make_window(
            saved_port="DEMO",
            ports=BLUETOOTH_PORTS,
        )
        self.assertEqual(
            [window.port.itemText(i) for i in range(window.port.count())],
            ["DEMO"],
        )
        self.assertEqual(window.port.currentText(), "DEMO")
        self.assertIsInstance(window.backend, DemoBackend)
        self.assertTrue(window.backend.connected)
        self.assertEqual(window.backend.snapshot().port, "DEMO")

    def test_stale_saved_bluetooth_com_is_never_added_or_connected(self) -> None:
        window, _settings = self.make_window(
            saved_port="COM3",
            ports=BLUETOOTH_PORTS,
        )
        self.assertEqual(
            [window.port.itemText(i) for i in range(window.port.count())],
            ["DEMO"],
        )
        self.assertEqual(window.port.currentText(), "DEMO")
        self.assertTrue(window.backend.connected)
        self.assertEqual(window.backend.snapshot().port, "DEMO")

    def test_valid_ch340_is_available_but_does_not_replace_default_demo(self) -> None:
        window, _settings = self.make_window(
            saved_port="DEMO",
            ports=[*BLUETOOTH_PORTS, CH340_PORT],
        )
        self.assertEqual(
            [window.port.itemText(i) for i in range(window.port.count())],
            ["DEMO", "COM7"],
        )
        self.assertEqual(window.port.currentText(), "DEMO")
        self.assertTrue(window.backend.connected)
        self.assertEqual(window.backend.snapshot().port, "DEMO")

    def test_valid_ch340_remains_selectable_without_auto_connecting(self) -> None:
        window, _settings = self.make_window(
            saved_port="COM7",
            ports=[*BLUETOOTH_PORTS, CH340_PORT],
        )
        self.assertEqual(
            [window.port.itemText(i) for i in range(window.port.count())],
            ["DEMO", "COM7"],
        )
        self.assertEqual(window.port.currentText(), "COM7")
        self.assertFalse(window.backend.connected)


if __name__ == "__main__":
    unittest.main()
