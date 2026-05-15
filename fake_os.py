import pygame
import sys
import datetime
import math
import random
import os

pygame.init()

# ── Constants ──────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Palette (flat dark theme)
C_BG        = (15,  20,  30)
C_TASKBAR   = (10,  14,  22)
C_DOCK      = (20,  28,  45)
C_WIN_BAR   = (30,  40,  60)
C_WIN_BG    = (18,  24,  36)
C_WIN_BORD  = (50,  70, 110)
C_ACCENT    = (80, 140, 255)
C_ACCENT2   = (50, 200, 150)
C_RED       = (220,  70,  70)
C_YELLOW    = (220, 180,  50)
C_GREEN     = (70,  200,  90)
C_TEXT      = (210, 220, 240)
C_SUBTEXT   = (110, 130, 160)
C_HOVER     = (40,  55,  85)
C_ICON_BG   = (30,  42,  68)

TASKBAR_H   = 42
ICON_SIZE   = 56
ICON_PAD    = 18

# ── Fonts ──────────────────────────────────────────────────────────────────────
font_sm  = pygame.font.SysFont("Segoe UI", 13)
font_md  = pygame.font.SysFont("Segoe UI", 15, bold=True)
font_lg  = pygame.font.SysFont("Segoe UI", 22, bold=True)
font_xl  = pygame.font.SysFont("Consolas", 32, bold=True)
font_clock = pygame.font.SysFont("Segoe UI", 14, bold=True)

# ── Helpers ────────────────────────────────────────────────────────────────────
def draw_rounded_rect(surf, color, rect, r=8, alpha=None):
    if alpha is not None:
        s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color, alpha), (0, 0, rect[2], rect[3]), border_radius=r)
        surf.blit(s, (rect[0], rect[1]))
    else:
        pygame.draw.rect(surf, color, rect, border_radius=r)

def draw_text(surf, text, font, color, x, y, center=False):
    t = font.render(text, True, color)
    if center:
        x -= t.get_width() // 2
    surf.blit(t, (x, y))
    return t.get_width()

# ── Desktop Icons ──────────────────────────────────────────────────────────────
class DesktopIcon:
    def __init__(self, label, icon_char, color, x, y, on_click):
        self.label = label
        self.icon_char = icon_char
        self.color = color
        self.rect = pygame.Rect(x, y, ICON_SIZE, ICON_SIZE + 20)
        self.on_click = on_click
        self.hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()

    def draw(self, surf):
        bg = C_HOVER if self.hovered else C_ICON_BG
        draw_rounded_rect(surf, bg, (self.rect.x, self.rect.y, ICON_SIZE, ICON_SIZE), r=12)
        t = font_xl.render(self.icon_char, True, self.color)
        surf.blit(t, (self.rect.x + ICON_SIZE//2 - t.get_width()//2,
                      self.rect.y + ICON_SIZE//2 - t.get_height()//2))
        lbl = font_sm.render(self.label, True, C_TEXT)
        surf.blit(lbl, (self.rect.x + ICON_SIZE//2 - lbl.get_width()//2,
                        self.rect.y + ICON_SIZE + 4))

# ── Base Window ────────────────────────────────────────────────────────────────
class Window:
    _next_z = 0

    def __init__(self, title, x, y, w, h, accent=C_ACCENT):
        self.title  = title
        self.rect   = pygame.Rect(x, y, w, h)
        self.accent = accent
        self.dragging = False
        self.drag_offset = (0, 0)
        self.minimised = False
        self.closed = False
        self.z = Window._get_z()
        self.surface = pygame.Surface((w, h - 32), pygame.SRCALPHA)

    @staticmethod
    def _get_z():
        Window._next_z += 1
        return Window._next_z

    def bring_to_front(self):
        self.z = Window._get_z()

    # --- titlebar geometry ---
    @property
    def bar_rect(self):
        return pygame.Rect(self.rect.x, self.rect.y, self.rect.w, 32)

    def _btn(self, idx):
        return pygame.Rect(self.rect.right - 20 - idx * 26, self.rect.y + 8, 16, 16)

    def handle_event(self, event, all_windows):
        if self.minimised or self.closed:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.bring_to_front()
                # close btn
                if self._btn(0).collidepoint(event.pos):
                    self.closed = True
                    return
                # minimise
                if self._btn(1).collidepoint(event.pos):
                    self.minimised = True
                    return
                # drag
                if self.bar_rect.collidepoint(event.pos):
                    self.dragging = True
                    self.drag_offset = (event.pos[0] - self.rect.x,
                                       event.pos[1] - self.rect.y)

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        if event.type == pygame.MOUSEMOTION and self.dragging:
            nx = event.pos[0] - self.drag_offset[0]
            ny = event.pos[1] - self.drag_offset[1]
            ny = max(0, min(ny, HEIGHT - TASKBAR_H - self.rect.h))
            nx = max(0, min(nx, WIDTH - self.rect.w))
            self.rect.topleft = (nx, ny)

    def draw_chrome(self, surf):
        # window background
        draw_rounded_rect(surf, C_WIN_BG, self.rect, r=10)
        pygame.draw.rect(surf, C_WIN_BORD, self.rect, 1, border_radius=10)
        # titlebar
        draw_rounded_rect(surf, C_WIN_BAR,
                          (self.rect.x, self.rect.y, self.rect.w, 32), r=10)
        # accent stripe
        pygame.draw.rect(surf, self.accent,
                         (self.rect.x, self.rect.y + 30, self.rect.w, 2))
        # title
        draw_text(surf, self.title, font_md, C_TEXT,
                  self.rect.x + 14, self.rect.y + 8)
        # buttons
        pygame.draw.circle(surf, C_RED,    self._btn(0).center, 7)
        pygame.draw.circle(surf, C_YELLOW, self._btn(1).center, 7)
        pygame.draw.circle(surf, C_GREEN,  self._btn(2).center, 7)

    def draw_content(self, surf):
        pass  # override

    def draw(self, surf):
        if self.minimised or self.closed:
            return
        self.draw_chrome(surf)
        # clip content
        clip = pygame.Rect(self.rect.x + 1, self.rect.y + 32,
                           self.rect.w - 2, self.rect.h - 33)
        old_clip = surf.get_clip()
        surf.set_clip(clip)
        self.draw_content(surf)
        surf.set_clip(old_clip)

# ── Notepad Window ─────────────────────────────────────────────────────────────
class NotepadWindow(Window):
    def __init__(self):
        super().__init__("Notepad", 180, 120, 500, 360, C_ACCENT2)
        self.lines = ["Welcome to FakeOS Notepad!", "", "Start typing..."]
        self.cursor_line = 2
        self.cursor_col  = len(self.lines[2])
        self.active = True

    def handle_event(self, event, all_windows):
        super().handle_event(event, all_windows)
        if self.minimised or self.closed:
            return
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                left  = self.lines[self.cursor_line][:self.cursor_col]
                right = self.lines[self.cursor_line][self.cursor_col:]
                self.lines[self.cursor_line] = left
                self.cursor_line += 1
                self.lines.insert(self.cursor_line, right)
                self.cursor_col = 0
            elif event.key == pygame.K_BACKSPACE:
                if self.cursor_col > 0:
                    l = self.lines[self.cursor_line]
                    self.lines[self.cursor_line] = l[:self.cursor_col-1] + l[self.cursor_col:]
                    self.cursor_col -= 1
                elif self.cursor_line > 0:
                    prev_len = len(self.lines[self.cursor_line - 1])
                    self.lines[self.cursor_line-1] += self.lines.pop(self.cursor_line)
                    self.cursor_line -= 1
                    self.cursor_col = prev_len
            elif event.key == pygame.K_LEFT:
                self.cursor_col = max(0, self.cursor_col - 1)
            elif event.key == pygame.K_RIGHT:
                self.cursor_col = min(len(self.lines[self.cursor_line]), self.cursor_col + 1)
            elif event.key == pygame.K_UP:
                if self.cursor_line > 0:
                    self.cursor_line -= 1
                    self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_line]))
            elif event.key == pygame.K_DOWN:
                if self.cursor_line < len(self.lines) - 1:
                    self.cursor_line += 1
                    self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_line]))
            else:
                ch = event.unicode
                if ch:
                    l = self.lines[self.cursor_line]
                    self.lines[self.cursor_line] = l[:self.cursor_col] + ch + l[self.cursor_col:]
                    self.cursor_col += 1

    def draw_content(self, surf):
        cx, cy = self.rect.x + 8, self.rect.y + 38
        line_h = 20
        for i, line in enumerate(self.lines):
            col = C_TEXT
            t = font_sm.render(line, True, col)
            surf.blit(t, (cx, cy + i * line_h))
            # cursor
            if i == self.cursor_line:
                pre = font_sm.render(line[:self.cursor_col], True, col)
                px = cx + pre.get_width()
                tick = (pygame.time.get_ticks() // 500) % 2
                if tick == 0:
                    pygame.draw.line(surf, C_ACCENT,
                                     (px, cy + i*line_h),
                                     (px, cy + i*line_h + 16), 2)

# ── Terminal Window ────────────────────────────────────────────────────────────
COMMANDS = {
    "help":  "Commands: help, about, date, echo, clear, ls, whoami, color",
    "about": "FakeOS v1.0 — built with Python & Pygame",
    "date":  lambda: datetime.datetime.now().strftime("%A, %d %B %Y  %H:%M:%S"),
    "whoami":"user@fakeos",
    "ls":    "Desktop/  Documents/  Downloads/  .config/",
    "color": "Try: color red | green | blue",
}

class TerminalWindow(Window):
    def __init__(self):
        super().__init__("Terminal", 300, 160, 560, 380, C_ACCENT)
        self.history = ["FakeOS Terminal — type 'help'", ""]
        self.input = ""
        self.font = pygame.font.SysFont("Consolas", 13)

    def handle_event(self, event, all_windows):
        super().handle_event(event, all_windows)
        if self.minimised or self.closed:
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._run(self.input.strip())
                self.input = ""
            elif event.key == pygame.K_BACKSPACE:
                self.input = self.input[:-1]
            else:
                if event.unicode:
                    self.input += event.unicode

    def _run(self, cmd):
        self.history.append(f"$ {cmd}")
        if not cmd:
            self.history.append("")
            return
        parts = cmd.split(None, 1)
        key   = parts[0].lower()
        arg   = parts[1] if len(parts) > 1 else ""
        if key == "clear":
            self.history = []
        elif key == "echo":
            self.history.append(arg)
        elif key in COMMANDS:
            v = COMMANDS[key]
            self.history.append(v() if callable(v) else v)
        else:
            self.history.append(f"Command not found: {key}")
        self.history.append("")

    def draw_content(self, surf):
        lh = 17
        cx, cy = self.rect.x + 8, self.rect.y + 36
        visible_lines = (self.rect.h - 60) // lh
        lines = self.history[-visible_lines:]
        for i, line in enumerate(lines):
            col = C_ACCENT2 if line.startswith("$") else C_TEXT
            t = self.font.render(line, True, col)
            surf.blit(t, (cx, cy + i * lh))
        # prompt line
        py = cy + len(lines) * lh
        prompt = f"$ {self.input}_"
        pt = self.font.render(prompt, True, C_ACCENT)
        surf.blit(pt, (cx, py))

# ── Clock / Info Window ────────────────────────────────────────────────────────
class ClockWindow(Window):
    def __init__(self):
        super().__init__("Clock", 800, 200, 300, 260, (200, 80, 255))

    def draw_content(self, surf):
        now = datetime.datetime.now()
        cx = self.rect.centerx
        cy = self.rect.y + 110

        # Analog clock
        r  = 80
        pygame.draw.circle(surf, C_DOCK, (cx, cy), r)
        pygame.draw.circle(surf, C_WIN_BORD, (cx, cy), r, 2)

        def hand(angle_deg, length, color, width):
            rad = math.radians(angle_deg - 90)
            ex  = int(cx + length * math.cos(rad))
            ey  = int(cy + length * math.sin(rad))
            pygame.draw.line(surf, color, (cx, cy), (ex, ey), width)

        sec_ang  = now.second * 6
        min_ang  = now.minute * 6 + now.second * 0.1
        hour_ang = (now.hour % 12) * 30 + now.minute * 0.5

        hand(hour_ang, 42, C_TEXT,    4)
        hand(min_ang,  62, C_ACCENT,  3)
        hand(sec_ang,  70, C_RED,     1)
        pygame.draw.circle(surf, C_ACCENT, (cx, cy), 5)

        # Digital
        ds = now.strftime("%H:%M:%S")
        dt = font_lg.render(ds, True, C_TEXT)
        surf.blit(dt, (cx - dt.get_width()//2, self.rect.y + 200))

# ── Calculator Window ──────────────────────────────────────────────────────────
class CalcWindow(Window):
    BUTTONS = [
        ["C", "±", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "−"],
        ["1", "2", "3", "+"],
        ["0",      ".", "="],
    ]

    def __init__(self):
        super().__init__("Calculator", 500, 140, 280, 380, C_YELLOW)
        self.display = "0"
        self.pending = None
        self.op      = None
        self.reset   = False

    def _btn_rect(self, row, col, colspan=1):
        bw, bh = 56, 52
        pad = 8
        ox  = self.rect.x + pad + col * (bw + pad)
        oy  = self.rect.y + 80 + row * (bh + pad)
        return pygame.Rect(ox, oy, bw * colspan + pad * (colspan - 1), bh)

    def _press(self, label):
        d = self.display
        if label.isdigit():
            if d == "0" or self.reset:
                self.display = label
                self.reset   = False
            else:
                self.display = d + label
        elif label == ".":
            if self.reset:
                self.display = "0."
                self.reset = False
            elif "." not in d:
                self.display = d + "."
        elif label == "C":
            self.display = "0"
            self.pending = None
            self.op      = None
        elif label == "±":
            self.display = str(-float(d)) if float(d) != 0 else "0"
        elif label == "%":
            self.display = str(float(d) / 100)
        elif label in ("÷", "×", "−", "+"):
            self.pending = float(d)
            self.op      = label
            self.reset   = True
        elif label == "=":
            if self.op and self.pending is not None:
                a, b = self.pending, float(d)
                if self.op == "÷":
                    r = a / b if b != 0 else "Err"
                elif self.op == "×":
                    r = a * b
                elif self.op == "−":
                    r = a - b
                else:
                    r = a + b
                self.display = str(int(r)) if isinstance(r, float) and r == int(r) else str(r)
                self.pending = None
                self.op      = None
                self.reset   = True
        # trim long floats
        try:
            f = float(self.display)
            if f == int(f) and "." not in self.display:
                pass
            elif "." in self.display:
                self.display = f"{f:.8g}"
        except:
            pass

    def handle_event(self, event, all_windows):
        super().handle_event(event, all_windows)
        if self.minimised or self.closed:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for row_i, row in enumerate(self.BUTTONS):
                for col_i, label in enumerate(row):
                    colspan = 2 if label == "0" else 1
                    r = self._btn_rect(row_i, col_i, colspan)
                    if label == "0":
                        pass  # handled below
                    if r.collidepoint(event.pos):
                        self._press(label)
                        break
            # special zero button (colspan 2)
            r0 = self._btn_rect(4, 0, 2)
            if r0.collidepoint(event.pos):
                self._press("0")

    def draw_content(self, surf):
        # display
        draw_rounded_rect(surf, C_DOCK,
                          (self.rect.x + 8, self.rect.y + 36, self.rect.w - 16, 38), r=6)
        dt = font_lg.render(self.display, True, C_TEXT)
        surf.blit(dt, (self.rect.right - 20 - dt.get_width(),
                       self.rect.y + 44))

        for row_i, row in enumerate(self.BUTTONS):
            skip = False
            for col_i, label in enumerate(row):
                if skip:
                    skip = False
                    continue
                colspan = 2 if label == "0" else 1
                if label == "0":
                    skip = True
                r = self._btn_rect(row_i, col_i, colspan)
                is_op = label in ("÷", "×", "−", "+", "=")
                is_fn = label in ("C", "±", "%")
                color = C_ACCENT if is_op else (C_HOVER if is_fn else C_WIN_BAR)
                if label == "=":
                    color = C_ACCENT2
                draw_rounded_rect(surf, color, r, r=8)
                lt = font_md.render(label, True, C_TEXT)
                surf.blit(lt, (r.centerx - lt.get_width()//2,
                               r.centery - lt.get_height()//2))

# ── Paint Window ───────────────────────────────────────────────────────────────
class PaintWindow(Window):
    COLORS = [(220,70,70),(220,180,50),(70,200,90),(80,140,255),
              (200,80,255),(255,255,255),(30,30,30),(160,100,50)]

    def __init__(self):
        super().__init__("Paint", 100, 80, 600, 440, (255, 120, 80))
        self.canvas = pygame.Surface((self.rect.w - 2, self.rect.h - 80))
        self.canvas.fill((255, 255, 255))
        self.drawing = False
        self.last_pos = None
        self.sel_color = (30, 30, 30)
        self.brush_size = 4

    def _canvas_rect(self):
        return pygame.Rect(self.rect.x + 1, self.rect.y + 72,
                           self.rect.w - 2, self.rect.h - 80)

    def _palette_rect(self, i):
        return pygame.Rect(self.rect.x + 8 + i * 28, self.rect.y + 36, 22, 22)

    def handle_event(self, event, all_windows):
        super().handle_event(event, all_windows)
        if self.minimised or self.closed:
            return

        # palette
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, c in enumerate(self.COLORS):
                if self._palette_rect(i).collidepoint(event.pos):
                    self.sel_color = c
                    return
            # eraser
            er = pygame.Rect(self.rect.x + 8 + len(self.COLORS)*28 + 8,
                             self.rect.y + 36, 22, 22)
            if er.collidepoint(event.pos):
                self.sel_color = (255, 255, 255)
                return
            # brush size
            for bi, bs in enumerate([2, 6, 12]):
                br = pygame.Rect(self.rect.x + 8 + len(self.COLORS)*28 + 42 + bi*28,
                                 self.rect.y + 36, 22, 22)
                if br.collidepoint(event.pos):
                    self.brush_size = bs
                    return

        cr = self._canvas_rect()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if cr.collidepoint(event.pos):
                self.drawing = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.drawing = False
            self.last_pos = None
        if event.type == pygame.MOUSEMOTION and self.drawing:
            if cr.collidepoint(event.pos):
                lx = event.pos[0] - cr.x
                ly = event.pos[1] - cr.y
                if self.last_pos:
                    pygame.draw.line(self.canvas, self.sel_color,
                                     self.last_pos, (lx, ly),
                                     self.brush_size)
                pygame.draw.circle(self.canvas, self.sel_color, (lx, ly), self.brush_size//2)
                self.last_pos = (lx, ly)
            else:
                self.last_pos = None

    def draw_content(self, surf):
        # palette
        for i, c in enumerate(self.COLORS):
            r = self._palette_rect(i)
            pygame.draw.rect(surf, c, r, border_radius=4)
            if c == self.sel_color:
                pygame.draw.rect(surf, C_TEXT, r, 2, border_radius=4)
        # eraser
        er = pygame.Rect(self.rect.x + 8 + len(self.COLORS)*28 + 8,
                         self.rect.y + 36, 22, 22)
        draw_rounded_rect(surf, (255,255,255), er, r=4)
        draw_text(surf, "E", font_sm, (0,0,0), er.x+5, er.y+4)
        if self.sel_color == (255,255,255):
            pygame.draw.rect(surf, C_TEXT, er, 2, border_radius=4)
        # brush sizes
        for bi, bs in enumerate([2, 6, 12]):
            br = pygame.Rect(self.rect.x + 8 + len(self.COLORS)*28 + 42 + bi*28,
                             self.rect.y + 36, 22, 22)
            draw_rounded_rect(surf, C_DOCK, br, r=4)
            pygame.draw.circle(surf, C_TEXT,
                                (br.centerx, br.centery), bs//2 + 1)
            if bs == self.brush_size:
                pygame.draw.rect(surf, C_ACCENT, br, 2, border_radius=4)
        # canvas
        cr = self._canvas_rect()
        surf.blit(self.canvas, cr.topleft)

# ── Context Menu ───────────────────────────────────────────────────────────────
class ContextMenu:
    def __init__(self, x, y, items, callbacks):
        self.items = items
        self.callbacks = callbacks
        iw = max(font_sm.size(i)[0] for i in items) + 32
        self.rect = pygame.Rect(x, y, iw, len(items) * 28 + 8)
        self.visible = True
        self.hovered = -1

    def handle_event(self, event):
        if not self.visible:
            return
        if event.type == pygame.MOUSEMOTION:
            for i, item_rect in enumerate(self._item_rects()):
                self.hovered = i if item_rect.collidepoint(event.pos) else self.hovered
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, item_rect in enumerate(self._item_rects()):
                if item_rect.collidepoint(event.pos):
                    self.callbacks[i]()
                    self.visible = False
                    return
            self.visible = False

    def _item_rects(self):
        return [pygame.Rect(self.rect.x, self.rect.y + 4 + i * 28,
                            self.rect.w, 26)
                for i in range(len(self.items))]

    def draw(self, surf):
        if not self.visible:
            return
        draw_rounded_rect(surf, C_DOCK, self.rect, r=8)
        pygame.draw.rect(surf, C_WIN_BORD, self.rect, 1, border_radius=8)
        for i, (item, r) in enumerate(zip(self.items, self._item_rects())):
            if i == self.hovered:
                draw_rounded_rect(surf, C_HOVER, r, r=5)
            draw_text(surf, item, font_sm, C_TEXT, r.x + 12, r.y + 5)

# ── Main OS ────────────────────────────────────────────────────────────────────
class FakeOS:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("FakeOS")
        self.clock_tick = pygame.time.Clock()
        self.windows: list[Window] = []
        self.context_menu = None
        self._setup_desktop()
        self._make_wallpaper()

    def _make_wallpaper(self):
        self.wallpaper = pygame.Surface((WIDTH, HEIGHT))
        # gradient
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(10 + t * 5)
            g = int(15 + t * 10)
            b = int(30 + t * 40)
            pygame.draw.line(self.wallpaper, (r, g, b), (0, y), (WIDTH, y))
        # subtle grid
        for x in range(0, WIDTH, 60):
            pygame.draw.line(self.wallpaper, (255,255,255, 8), (x, 0), (x, HEIGHT - TASKBAR_H))
        for y in range(0, HEIGHT - TASKBAR_H, 60):
            pygame.draw.line(self.wallpaper, (255,255,255, 8), (0, y), (WIDTH, y))
        # floating particles
        rng = random.Random(42)
        for _ in range(60):
            px = rng.randint(0, WIDTH)
            py = rng.randint(0, HEIGHT - TASKBAR_H)
            pr = rng.randint(1, 3)
            alpha_surf = pygame.Surface((pr*2, pr*2), pygame.SRCALPHA)
            pygame.draw.circle(alpha_surf, (255,255,255,40), (pr,pr), pr)
            self.wallpaper.blit(alpha_surf, (px-pr, py-pr))

    def _open(self, cls):
        # only allow one instance per class
        for w in self.windows:
            if type(w) == cls and not w.closed:
                w.minimised = False
                w.bring_to_front()
                return
        self.windows.append(cls())

    def _setup_desktop(self):
        apps = [
            ("Notepad",    "📝", C_ACCENT2,   NotepadWindow),
            ("Terminal",   "⬛", C_ACCENT,     TerminalWindow),
            ("Clock",      "🕐", (200,80,255), ClockWindow),
            ("Calculator", "🔢", C_YELLOW,     CalcWindow),
            ("Paint",      "🎨", (255,120,80), PaintWindow),
        ]
        cols = 2
        self.desktop_icons = []
        for i, (name, icon, color, cls) in enumerate(apps):
            col = i % cols
            row = i // cols
            x = 30 + col * (ICON_SIZE + ICON_PAD + 40)
            y = 30 + row * (ICON_SIZE + 40)
            c = cls  # capture
            self.desktop_icons.append(
                DesktopIcon(name, icon, color, x, y, lambda c=c: self._open(c))
            )

    # ---------- taskbar ----------
    def _draw_taskbar(self):
        s = self.screen
        pygame.draw.rect(s, C_TASKBAR, (0, HEIGHT - TASKBAR_H, WIDTH, TASKBAR_H))
        pygame.draw.line(s, C_WIN_BORD, (0, HEIGHT - TASKBAR_H), (WIDTH, HEIGHT - TASKBAR_H))

        # Start button
        sw = 80
        sr = pygame.Rect(8, HEIGHT - TASKBAR_H + 5, sw, 32)
        draw_rounded_rect(s, C_ACCENT, sr, r=6)
        draw_text(s, "⊞  Menu", font_md, C_TEXT, sr.x + 10, sr.y + 7)

        # Task buttons for open (non-closed) windows
        tx = sw + 24
        for w in sorted(self.windows, key=lambda x: x.z):
            if w.closed:
                continue
            tw = 140
            tr = pygame.Rect(tx, HEIGHT - TASKBAR_H + 5, tw, 32)
            bg = C_HOVER if not w.minimised else C_DOCK
            draw_rounded_rect(s, bg, tr, r=5)
            # accent underline if active
            if not w.minimised:
                pygame.draw.rect(s, w.accent,
                                 (tr.x, tr.bottom - 3, tr.w, 3), border_radius=2)
            lbl = w.title[:14]
            draw_text(s, lbl, font_sm, C_TEXT, tr.x + 8, tr.y + 9)
            tx += tw + 6

        # Clock
        now = datetime.datetime.now()
        ts  = now.strftime("%H:%M")
        ds  = now.strftime("%d/%m/%Y")
        tw  = font_clock.render(ts, True, C_TEXT)
        dw  = font_clock.render(ds, True, C_SUBTEXT)
        s.blit(tw, (WIDTH - 80, HEIGHT - TASKBAR_H + 6))
        s.blit(dw, (WIDTH - 80, HEIGHT - TASKBAR_H + 22))

    def run(self):
        running = True
        while running:
            self.clock_tick.tick(FPS)
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    running = False

                # context menu on desktop right-click
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
                    if event.pos[1] < HEIGHT - TASKBAR_H:
                        self.context_menu = ContextMenu(
                            *event.pos,
                            ["New Notepad", "Open Terminal", "Open Clock",
                             "Open Calculator", "Open Paint", "── separator ──",
                             "Exit FakeOS"],
                            [
                                lambda: self._open(NotepadWindow),
                                lambda: self._open(TerminalWindow),
                                lambda: self._open(ClockWindow),
                                lambda: self._open(CalcWindow),
                                lambda: self._open(PaintWindow),
                                lambda: None,
                                lambda: pygame.event.post(pygame.event.Event(pygame.QUIT)),
                            ]
                        )

                # context menu eats events first
                if self.context_menu and self.context_menu.visible:
                    self.context_menu.handle_event(event)
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        pass  # consumed
                    continue

                # desktop icons
                for icon in self.desktop_icons:
                    icon.handle_event(event)

                # windows (top-z first for event priority)
                for w in sorted(self.windows, key=lambda x: -x.z):
                    w.handle_event(event, self.windows)

            # prune closed windows
            self.windows = [w for w in self.windows if not w.closed]

            # ── Draw ──────────────────────────────────────────────────────────
            self.screen.blit(self.wallpaper, (0, 0))

            for icon in self.desktop_icons:
                icon.draw(self.screen)

            # draw windows back-to-front
            for w in sorted(self.windows, key=lambda x: x.z):
                w.draw(self.screen)

            self._draw_taskbar()

            if self.context_menu and self.context_menu.visible:
                self.context_menu.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    FakeOS().run()
