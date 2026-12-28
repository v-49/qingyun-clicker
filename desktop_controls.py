"""Small controls shared by the main window and its dialogs."""
import time
from PySide6.QtCore import Qt, QVariantAnimation, QEasingCurve, QRectF
from PySide6.QtGui import QIcon, QPainter, QColor, QPixmap, QPen
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QPushButton, QStyle, QStyleOptionButton,
                              QDialog, QVBoxLayout, QTextBrowser, QLabel, QHBoxLayout)

ICONS = {
    "updown": '<path d="m7 9 5-5 5 5m-10 6 5 5 5-5"/>',
    "grip": '<path stroke-width="3" d="M8 5h.1M16 5h.1M8 12h.1M16 12h.1M8 19h.1M16 19h.1"/>',
    "down": '<path d="m6 9 6 6 6-6"/>',
    "right": '<path d="m9 6 6 6-6 6"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.1 9a3 3 0 1 1 4.7 2.5Q12 12.4 12 14m0 3v.15"/>',
    "timer": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.7 2"/>',
    "moon": '<path d="M21 14A9 9 0 0 1 10 3a9 9 0 1 0 11 11Z"/>',
    "record": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4" fill="currentColor"/>',
    "plus": '<path d="M5 12h14M12 5v14"/>',
    "minus": '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12h7"/>',
    "more": '<path d="M5 12h.1M12 12h.1M19 12h.1" stroke-width="3.4"/>',
    "play": '<path d="M7 5a1 1 0 0 1 1.5-.88l12 7a1 1 0 0 1 0 1.76l-12 7A1 1 0 0 1 7 19Z" fill="currentColor"/>',
    "stop": '<rect x="5" y="5" width="14" height="14" rx="3" fill="currentColor"/>',
    "check": '<path d="m5 12 4.5 4.5L19 7" stroke-width="2.5"/>',
    "folder": '<path d="M3 7V5a1.5 1.5 0 0 1 1.5-1.5h5L12 6h7.5A1.5 1.5 0 0 1 21 7.5V18a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18V7zm0 2h18"/>',
    "link": '<path d="m9 15 6-6m-4.5-3L12 4.5a5.3 5.3 0 0 1 7.5 7.5L18 13.5M13.5 18 12 19.5a5.3 5.3 0 0 1-7.5-7.5L6 10.5"/>',
}


def icon(name, color="#566576", size=16):
    shape = ICONS[name].replace("currentColor",color)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8">{shape}</svg>'
    p = QPixmap(size * 3, size * 3)
    p.fill(Qt.GlobalColor.transparent)
    painter = QPainter(p)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    p.setDevicePixelRatio(3)
    return QIcon(p)


def restyle(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def motion_enabled(widget):
    return widget.style().styleHint(QStyle.StyleHint.SH_Widget_Animation_Duration, None, widget) > 0


class EnableSwitch(QPushButton):
    """Keep native button roles and keyboard operation, expose checked state."""
    def __init__(self):
        super().__init__("启")
        self.setAccessibleName("停用这条动作")
        self.setCheckable(True)
        self.setChecked(True)
        self.setFixedSize(40, 32)
        self.setObjectName("switch")
        self.animation = QVariantAnimation(self)
        self.animation.setDuration(155)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.valueChanged.connect(self.update_position)
        self.pos_fraction = 1.0
        self.toggled.connect(self.animate)

    def update_position(self, value):
        self.pos_fraction = value
        self.update()

    def animate(self, checked):
        self.animation.stop()
        self.setAccessibleName("停用这条动作" if checked else "启用这条动作")
        if not self.isVisible() or not motion_enabled(self):
            self.update_position(float(checked))
            return
        self.animation.setStartValue(self.pos_fraction)
        self.animation.setEndValue(float(checked))
        self.animation.start()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(.53)
        p.setPen(Qt.PenStyle.NoPen)
        checked = self.isChecked()
        track = QColor("#1378ed" if checked else "#b7c0cc")
        p.setBrush(track.darker(115 if self.isDown() else 105 if self.underMouse() else 100))
        p.drawRoundedRect(QRectF(2, 6, 36, 21), 10.5, 10.5)
        fraction = self.pos_fraction if self.animation.state() == QVariantAnimation.State.Running else int(checked)
        p.setBrush(QColor("white"))
        stretch = 3 if self.isDown() else 0
        p.drawRoundedRect(QRectF(4 + (15 - stretch) * fraction, 8, 17 + stretch, 17), 8.5, 8.5)
        if self.hasFocus():
            p.setPen(QPen(QColor("#0063cc"), 1))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(.5, 4, 39, 25), 12, 12)
        p.end()


class TimerButton(QPushButton):
    """The icon doubles as the switch affordance. The label never moves on hover."""
    ICON_WIDTH = 31

    def __init__(self):
        super().__init__("定时关机")
        self.setObjectName("timerButton")
        self.setFixedSize(96, 34)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.blank = False
        self.locked = False
        self.origin = None
        self.swiped = False
        self.pressed_icon = False
        self.keyboard_focus = False
        self.accumulated = 0
        self.last_wheel = 0
        self.fade = QVariantAnimation(self)
        self.fade.setDuration(110)
        self.fade.valueChanged.connect(lambda _: self.update())
        self.slider = QVariantAnimation(self)
        self.slider.setDuration(165)
        self.slider.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.slider.valueChanged.connect(lambda _: self.update())
        self.icons = [icon("timer"), icon("moon", "#0067cf")]
        self.arrows = icon("updown", "#086bcf")
        self.present()

    def hint_visible(self):
        return not self.locked and (self.underMouse() or self.keyboard_focus)

    def refresh_hint(self):
        target = float(self.hint_visible())
        current = self.fade.currentValue() or 0.
        self.fade.stop()
        if not motion_enabled(self) or current == target:
            self.update()
            return
        self.fade.setStartValue(current)
        self.fade.setEndValue(target)
        self.fade.start()

    def enterEvent(self, event):
        super().enterEvent(event)
        self.refresh_hint()

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.accumulated = 0
        self.refresh_hint()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.keyboard_focus = event.reason() in (Qt.FocusReason.TabFocusReason, Qt.FocusReason.BacktabFocusReason)
        self.refresh_hint()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.keyboard_focus = False
        self.refresh_hint()

    def present(self, remaining=None):
        self.locked = remaining is not None
        name = "黑屏" if self.blank else "关机"
        if self.locked:
            self.slider.stop()
            h, rem = divmod(remaining, 3600)
            m, s = divmod(rem, 60)
            clock = (f"{h}:" if h else "") + f"{m:02d}:{s:02d}"
            self.setText(f"{name} {clock}")
            self.setToolTip(f"点击取消定时{name}")
        else:
            self.setText("定时" + name)
            self.setToolTip("滚动或点击箭头切换关机与黑屏，点击文字设置时间")
        self.setAccessibleName(("取消" if self.locked else "设置") + self.text())
        self.setAccessibleDescription("点击取消" if self.locked else "按上下方向键切换关机与黑屏，按空格设置时间")
        if bool(self.property("active")) != self.locked:
            self.setProperty("active", self.locked)
            restyle(self)
            self.refresh_hint()
        self.update()

    def switch(self, direction=1):
        if self.locked:
            return
        self.blank = not self.blank
        self.present()
        self.slider.stop()
        if not motion_enabled(self):
            return
        self.slider.setStartValue(float(32 * direction))
        self.slider.setEndValue(0.0)
        self.slider.start()

    def wheelEvent(self, event):
        event.accept()
        if self.locked:
            return
        delta = event.angleDelta().y() or event.pixelDelta().y() * 3
        if not delta:
            return
        now = time.monotonic()
        if now - self.last_wheel > .16 or self.accumulated * delta < 0:
            self.accumulated = 0
        self.last_wheel = now
        # One trackpad gesture can send a long tail of momentum events.
        if abs(self.accumulated) < 80:
            self.accumulated += delta
            if abs(self.accumulated) >= 80:
                self.switch(1 if delta > 0 else -1)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Up, Qt.Key.Key_Down):
            if not event.isAutoRepeat():
                self.switch(1 if event.key() == Qt.Key.Key_Up else -1)
            event.accept()
            return
        if event.key() in (Qt.Key.Key_Enter, Qt.Key.Key_Return):
            if not event.isAutoRepeat():
                self.click()
            event.accept()
            return
        super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.origin, self.swiped = event.position().y(), False
            self.pressed_icon = self.hint_visible() and event.position().x() < self.ICON_WIDTH
            self.keyboard_focus = False
            self.refresh_hint()
        super().mousePressEvent(event)

    def check_swipe(self, event):
        if self.origin is not None and not self.swiped and abs(event.position().y() - self.origin) >= 10:
            self.swiped = True
            self.setDown(False)
            self.switch(1 if self.origin > event.position().y() else -1)

    def mouseMoveEvent(self, event):
        self.check_swipe(event)
        if not self.swiped:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return super().mouseReleaseEvent(event)
        self.check_swipe(event)
        self.origin = None
        if self.swiped or self.pressed_icon:
            switch = (not self.swiped and self.isDown() and self.rect().contains(event.position().toPoint())
                      and event.position().x() < self.ICON_WIDTH)
            self.setDown(False)
            if switch:
                self.switch()
            self.swiped = self.pressed_icon = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        if self.locked:
            return super().paintEvent(event)
        p = QPainter(self)
        opt = QStyleOptionButton()
        self.initStyleOption(opt)
        opt.text = ""
        self.style().drawControl(QStyle.ControlElement.CE_PushButton, opt, p, self)
        mix = self.fade.currentValue() if self.fade.state() == QVariantAnimation.State.Running else float(self.hint_visible())
        p.setOpacity(mix)
        self.arrows.paint(p, 12, 9, 16, 16)
        p.setClipRect(4, 2, self.width()-8, 30)
        dy = int(self.slider.currentValue() or 0) if self.slider.state() == QVariantAnimation.State.Running else 0
        def draw(blank, y):
            p.setOpacity(1 - mix)
            self.icons[int(blank)].paint(p, 12, y+9, 16, 16)
            p.setOpacity(1.)
            p.setPen(QColor("#1062bf" if blank else "#273344"))
            p.drawText(31, y, 54, 34, Qt.AlignmentFlag.AlignCenter, "定时黑屏" if blank else "定时关机")
        draw(self.blank, dy)
        if dy:
            draw(not self.blank, dy - (32 if dy > 0 else -32))
        p.end()


GUIDE = [
    ("单键连点", "鼠标左键 · 每 150 ms", "点“添加动作”录入按键，选择间隔。适合单机放置、重复确认。"),
    ("持续按住", "W 持续按下", "选择“按住”，总开关停止时松开。适合模拟驾驶或长距离移动。"),
    ("替换按键", "A → B", "点“绑定”，触发键填 A，输出填 B，选跟随按住。适合单机动作游戏改键。"),
    ("按住连发", "X → X", "触发和输出都填 X，选按住连发。按住时重复，松开即停。"),
    ("短连发", "X → X ×3", "选择短连发并设为 3 次。点一次完成三次点按。"),
    ("组合动作", "侧键 → C + 右键", "在输出框依次录入 C、鼠标右键。用组合间隔控制先后。"),
    ("录制回放", "3 秒准备 · F9 停止", "点“录制动作”，切到目标窗口。结束后点录制名称编辑或试放。"),
]


class HelpDialog(QDialog):
    def __init__(self, owner):
        super().__init__(owner)
        self.setWindowTitle("使用说明")
        self.resize(640, 580)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 16)
        title = QLabel("你想怎么操作？")
        title.setObjectName("durationTitle")
        layout.addWidget(title)
        hotkey = "底部的启动和停止按钮" if owner.hotkey_failed else owner.hotkey_button.text()
        from html import escape
        layout.addWidget(QLabel(f"用 {escape(hotkey)} 控制当前组。自动动作直接运行，绑定动作等待触发。"))
        browser = QTextBrowser()
        browser.setStyleSheet("QTextBrowser {background:white; color:#263344; border:1px solid #e1e5ec; border-radius:10px; padding:6px;}")
        rows = "".join(f'<tr><td width="28%"><b>{name}</b><br><font color="#0867c6">{example}</font></td><td>{tip}</td></tr>'
                       for name, example, tip in GUIDE)
        browser.setHtml('<table width="100%" cellspacing="0" cellpadding="9">' + rows + '</table>'
                        '<p><b>间隔与持续</b>　间隔从本次按下算到下次按下，持续是按多久。重复时还需留出松开时间。录制行的间隔是整段播完后的等待。</p>'
                        '<p><b>定时</b>　在定时按钮上滚动、上下拖动或点击悬停时出现的箭头切换。也可以用 ↑ ↓ 切换。点击文字设置时间，再点倒计时取消。黑屏会停止动作并启动空白屏保，移动鼠标即可返回。退出软件会取消定时。</p>'
                        '<p><b>使用范围</b>　仅在允许自动化的游戏或软件中使用。这里列出的是玩法示例，具体游戏能否接收输入需自行验证。原生输入作用于前台，切换窗口前请停止。</p>')
        layout.addWidget(browser)
        line = QHBoxLayout()
        line.addStretch()
        done = QPushButton("知道了")
        done.setObjectName("primaryButton")
        done.clicked.connect(self.accept)
        line.addWidget(done)
        layout.addLayout(line)
