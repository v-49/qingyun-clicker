"""One writer per user. Migrate the previous release without writing back to it."""
import os
from PySide6.QtCore import QLockFile, QSettings, QStandardPaths
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from models import InputBinding, RecordedSequence


def app_settings():
    settings = QSettings("Clicker", "QingyunClicker")
    if not settings.contains("configuration/json"):
        for name in ("Clicker", "QingyunPreview22"):
            raw = QSettings("Clicker", name).value("configuration/json")
            if raw:
                settings.setValue("configuration/json", raw)
                settings.sync()
                break
    return settings


class SingleWindow:
    def __init__(self, key="QingyunClicker"):
        base = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
        self.lock = QLockFile(os.path.join(base, key + ".lock"))
        self.lock.setStaleLockTime(0)
        self.server = QLocalServer()
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        self.name = key + "-" + os.path.basename(os.path.expanduser("~"))

    def claim(self, wake):
        if not self.lock.tryLock(0):
            sock = QLocalSocket()
            sock.connectToServer(self.name)
            if not sock.waitForConnected(1200):
                raise RuntimeError("轻云连点器正在启动或退出，请稍后重试。")
            sock.disconnectFromServer()
            return False

        def handle():
            while self.server.hasPendingConnections():
                connection = self.server.nextPendingConnection()
                connection.disconnectFromServer()
                connection.deleteLater()
                wake()

        self.server.newConnection.connect(handle)
        if not self.server.listen(self.name):
            self.lock.unlock()
            raise RuntimeError("无法启动轻云连点器，请重试。")
        return True

    def close(self):
        self.server.close()
        if self.lock.isLocked():
            self.lock.unlock()


def validate_import(data):
    """Validate the whole file before any visible row, key or setting is replaced."""
    if (not isinstance(data, dict) or type(data.get("version")) is not int
            or data["version"] not in (1, 2) or not isinstance(data.get("groups"), list)
            or not data["groups"]):
        raise ValueError("请选择包含动作组的轻云配置文件。")
    groups = data["groups"]
    active = data.get("active_group", 0)
    if type(active) is not int or not 0 <= active < len(groups):
        raise ValueError("当前组编号无效。")
    if data.get("input_mode", "原生") not in ("原生", "AHK", "AHK窗口"):
        raise ValueError("无法识别输入方式。")
    if "global_hotkey" in data:
        key = InputBinding.from_dict(data["global_hotkey"])
        if not key or key.kind != "keyboard" or key.additional or key.code in (16, 17, 18, 91, 92):
            raise ValueError("总启停键无效，请检查配置。")
    for i, group in enumerate(groups, 1):
        if (not isinstance(group, dict) or not isinstance(group.get("actions"), list)
                or not isinstance(group.get("name", ""), str)):
            raise ValueError(f"第 {i} 组缺少有效的动作列表或名称。")
        for j, row in enumerate(group["actions"], 1):
            error = f"第 {i} 组第 {j} 行数据无效，已保留原配置。"
            if not isinstance(row, dict):
                raise ValueError(error)
            if row.get("sequence") is not None:
                try:
                    RecordedSequence.from_dict(row["sequence"])
                except (TypeError, ValueError, KeyError, OverflowError) as exc:
                    raise ValueError(error + " 请检查录制数据。") from exc
                if row.get("binding") is not None:
                    raise ValueError(error)
            elif row.get("binding") is not None and not InputBinding.from_dict(row["binding"]):
                raise ValueError(error)
            if row.get("trigger") is not None:
                trigger = InputBinding.from_dict(row["trigger"])
                if not trigger or trigger.additional or not (row.get("binding") or row.get("sequence")):
                    raise ValueError(error)
            if (row.get("mode", "repeat") not in ("repeat", "hold", "burst")
                    or row.get("automatic_mode", "repeat") not in ("repeat", "hold", "burst")
                    or (row.get("mode") == "burst" and not (row.get("trigger") or row.get("sequence")))):
                raise ValueError(error)
            for prop in ("enabled", "pass_original"):
                if prop in row and type(row[prop]) is not bool:
                    raise ValueError(error)
            seq = row.get("sequence") is not None
            for prop, low, high in (("interval_ms", 0 if seq else 1, 99999),
                                    ("press_ms", 0, 86400000 if seq else 99999),
                                    ("combo_gap_ms", 0, 99999), ("repeat_count", 1, 999)):
                if prop in row and (type(row[prop]) is not int or not low <= row[prop] <= high):
                    raise ValueError(error)
    return data
