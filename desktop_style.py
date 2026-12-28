"""Light desktop palette. Native window chrome and keyboard focus are retained."""
APP_QSS = """
QMainWindow, QWidget#root, QDialog {background:#f4f6fa; color:#192432}
QWidget {font-family:"Microsoft YaHei UI";font-size:13px;color:#202a39}
QPushButton,QSpinBox,QComboBox,QLineEdit {min-height:32px; padding:0 10px;background:#ffffff; border:1px solid #dce1ea;border-radius:8px;selection-background-color:#096eda;selection-color:white}
QPushButton:hover,QComboBox:hover,QSpinBox:hover {border-color:#b5c6d9;background:#f8fbff}
QPushButton:pressed {background:#e2ecf8;border-color:#a6bad3}
QPushButton:focus,QSpinBox:focus,QComboBox:focus,QLineEdit:focus {border-color:#2083f3}
QPushButton:disabled,QSpinBox:disabled,QComboBox:disabled,QLabel:disabled {background:#f5f6f8;color:#939dab;border-color:#eceef2}
QPushButton#primaryButton {background:#0872df;border:1px solid #0872df;color:white;min-width:72px;border-radius:9px;font-weight:600}
QPushButton#primaryButton:hover {background:#005fc8}
QPushButton#primaryButton:pressed {background:#014ca0}
QPushButton#primaryButton:focus {border-color:#004691}
QPushButton#primaryButton[running="true"] {background:#c73638; border-color:#c73638}
QPushButton#primaryButton[running="true"]:hover {background:#b02930;border-color:#b02930}
QPushButton#primaryButton[running="true"]:pressed {background:#951e26;border-color:#951e26}
QPushButton#primaryButton:disabled {background:#dae4f0;color:#758499;border-color:#dae4f0}
QPushButton#current {text-align:left;font-size:16px;font-weight:600;border:1px solid transparent;background:transparent;padding:0 4px}
QPushButton#current:hover,QPushButton#tool:hover,QPushButton#quietButton:hover {background:#e6ebf2}
QPushButton#tool,QPushButton#quietButton {padding:0 7px;color:#465264;background:transparent;border:1px solid transparent}
QPushButton#current:pressed,QPushButton#tool:pressed,QPushButton#quietButton:pressed {background:#d9e2ee}
QPushButton#quietButton:disabled {color:#9da6b3}
QPushButton#tool:focus,QPushButton#quietButton:focus,QPushButton#current:focus {border-color:#2287e6}
QPushButton#tool {padding:0;min-height:26px}
QPushButton#undo {background:#e4efff;color:#075cba;border:none; padding:0 8px}
QPushButton#undo:hover {background:#d7e8ff}
QPushButton#undo:pressed {background:#c1dcff}
QPushButton#hotkeyButton {padding:0 7px;font-weight:600}
QPushButton#hotkeyButton[failed="true"],QPushButton#timerButton[active="true"],QPushButton#recording[active="true"] {background:#fff1e5;color:#a24009;border-color:#f2d4b9}
QPushButton#timerButton,QPushButton#recording {padding:0 4px}
QPushButton#timerButton[active="true"] {font-size:12px;padding:0 2px}
QPushButton#timerButton[active="true"]:hover,QPushButton#recording[active="true"]:hover,QPushButton#hotkeyButton[failed="true"]:hover {background:#ffe5cc;border-color:#e8b988}
QPushButton#timerButton[active="true"]:pressed,QPushButton#recording[active="true"]:pressed,QPushButton#hotkeyButton[failed="true"]:pressed {background:#ffd8ae}
QPushButton#timerButton[active="true"]:focus,QPushButton#recording[active="true"]:focus,QPushButton#hotkeyButton[failed="true"]:focus {border-color:#ab5a16}
QLabel#meta,QLabel#groupCount,QLabel#globalLabel,QLabel#durationHint,QLabel#durationUnit {color:#5c6879;font-size:12px}
QLabel#meta[running="true"] {color:#057458;font-weight:600}
QLabel#meta[warning="true"] {color:#a24009}
QScrollArea#groupScroll,QWidget#groupsPanel {background:transparent;border:none}
QFrame#groupFrame {background:white;border:1px solid #dce2ea;border-radius:12px}
QFrame#groupFrame[active="true"] {border:1px solid #aacdf8}
QFrame#groupHeader {border:none;border-top-left-radius:11px;border-top-right-radius:11px; background:white}
QFrame#groupHeader[active="true"] {background:#ecf4ff}
QFrame#groupHeader[folded="true"] {border-radius:11px}
QPushButton#groupToggle,QPushButton#groupName,QPushButton#groupDelete {border:1px solid transparent;min-height:25px;background:transparent;padding:0}
QPushButton#groupToggle,QPushButton#groupDelete {width:26px}
QPushButton#groupName {font-size:14px;font-weight:600;text-align:left;padding:0 2px}
QPushButton#groupName[active="true"] {color:#075fbf}
QPushButton#groupDelete:hover,QPushButton#groupToggle:hover {background:#dfe9f5}
QPushButton#groupName:hover {color:#075fbf}
QPushButton#groupName:pressed,QPushButton#groupDelete:pressed,QPushButton#groupToggle:pressed {background:#d2e3f7}
QPushButton#groupName:focus,QPushButton#groupToggle:focus,QPushButton#groupDelete:focus {border-color:#93bffd}
QPushButton#emptyGroup {min-height:60px;background:transparent;border:1px solid transparent;color:#0669d1}
QPushButton#emptyGroup:hover {background:#f6faff}
QPushButton#emptyGroup:pressed {background:#e7f1fc}
QFrame#actionRow {min-height:52px;border:none;border-top:1px solid #ecf0f4;background:transparent}
QLabel#dragHandle:hover:enabled {background:#eaf2fc;border-radius:5px}
QPushButton#deleteAction {padding:0;min-height:24px;border:1px solid transparent;background:transparent}
QPushButton#deleteAction:hover {background:#ffe8e6}
QPushButton#deleteAction:pressed {background:#ffd4d1}
QWidget#executionControl {background:#edf0f5;border-radius:9px}
QPushButton#modeButton {min-height:26px;border:1px solid transparent;border-radius:7px;padding:0 3px;font-size:12px;background:transparent;color:#435064}
QPushButton#modeButton:hover {background:#e1e6ee}
QPushButton#modeButton:checked {background:white;border-color:#dce2e9;font-weight:600;color:#142136}
QPushButton#modeButton:pressed {background:#d3dfea;border-color:#c7d5e7}
QPushButton#modeButton:disabled {color:#8b96a4;background:transparent;border-color:transparent}
QPushButton#modeButton:focus,QPushButton#deleteAction:focus {border-color:#2884ed}
QPushButton#recordButton,QPushButton#captureField {text-align:left;padding:0 10px;font-weight:500}
QPushButton#bindButton {min-height:30px;padding:0 4px;font-size:12px;color:#566478}
QPushButton#bindButton[bound="true"],QPushButton#captureField[capturing="true"] {background:#eaf3ff;border-color:#c4ddff;color:#045ebd}
QPushButton#bindButton[bound="true"]:hover {background:#dfeeff}
QPushButton#bindButton[bound="true"]:pressed {background:#c8e2ff}
QFrame#intervalField {min-height:32px;max-height:32px;border:1px solid #dce2ea;background:white;border-radius:8px}
QFrame#intervalField:hover {border-color:#a9c6e9}
QFrame#intervalField:disabled {background:#f4f6f8;border-color:#eef1f6}
QFrame#intervalField[limited="true"]:enabled {background:#fff6e8;border-color:#e3b982}
QSpinBox#intervalSpin,QSpinBox#intervalSpin QLineEdit {min-width:44px;min-height:26px;border:0;background:transparent;padding:0}
QSpinBox#intervalSpin:focus {color:#0868cb}
QLabel#intervalUnit {font-size:12px;color:#647183;background:transparent}
QLabel#intervalUnit:disabled {color:#98a3af}
QLabel#capturePrompt {min-height:76px;background:white;border:1px dashed #b6c6dc;border-radius:10px;font-size:15px;font-weight:600}
QScrollBar:vertical {width:9px;background:transparent;margin:3px 0 3px 3px}
QScrollBar::handle:vertical {min-height:32px;border-radius:3px;background:#c3cbd6}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {background:transparent}
QLabel#durationTitle {font-size:18px;font-weight:600}
QLineEdit#durationInput {font-size:27px;border-radius:10px;padding:6px}
QLabel#bindingError {color:#ad3e16;font-size:12px}
QLabel#bindingPreview {color:#415367;font-size:12px}
QComboBox#bindingMode::drop-down {border:0;width:28px}
QComboBox#bindingMode::down-arrow {image:none}
QTableWidget,QComboBox QAbstractItemView {background:#fff;color:#192433;border:1px solid #dee4ea;gridline-color:#e9ecf1;selection-background-color:#e8f3ff;selection-color:#12549e}
QHeaderView::section {background:#e8edf5;border:0;padding:6px;color:#4f6075}
QMenu {background:white;border:1px solid #d5deeb;padding:5px}
QMenu::item {padding:7px 20px 7px 12px;border-radius:6px}
QMenu::item:selected {color:white;background:#0872df}
QMenu::item:disabled {color:#9ba7b4}
"""
