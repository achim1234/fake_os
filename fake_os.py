import pygame
import sys
import time
import random

pygame.init()

# ---------------- SCREEN ----------------
W, H = 1100, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("NEON FAKE OS")

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)
big = pygame.font.SysFont("consolas", 32)

# ---------------- COLORS ----------------
BG = (12, 14, 20)
PANEL = (25, 28, 40)
ACCENT = (0, 220, 255)
WHITE = (230, 230, 230)
GREEN = (0, 255, 120)
RED = (255, 80, 80)

# ---------------- STATE ----------------
windows = []
icons = []
start_menu = False
shutdown = False
boot_done = False
boot_start = time.time()

# fake filesystem
fake_fs = {
    "home": ["notes.txt", "todo.txt", "secret.log"],
}

# ---------------- WINDOW ----------------
class Window:
    def __init__(self, x, y, w, h, title="App", app="generic"):
        self.rect = pygame.Rect(x, y, w, h)
        self.title = title
        self.app = app
        self.drag = False
        self.offset = (0, 0)
        self.text = ""
        self.term = ["> help"]
        self.snake = Snake() if app == "snake" else None

    def draw(self):
        pygame.draw.rect(screen, PANEL, self.rect, border_radius=8)
        pygame.draw.rect(screen, ACCENT, (self.rect.x, self.rect.y, self.rect.w, 28), border_radius=8)

        screen.blit(font.render(self.title, True, (0, 0, 0)), (self.rect.x + 10, self.rect.y + 5))

        r = pygame.Rect(self.rect.x, self.rect.y + 28, self.rect.w, self.rect.h - 28)

        if self.app == "text":
            screen.blit(font.render(self.text[-300:], True, WHITE), (r.x + 10, r.y + 10))

        elif self.app == "about":
            for i, t in enumerate(["NEON OS", "pygame build", "fake system"]):
                screen.blit(font.render(t, True, WHITE), (r.x + 20, r.y + 20 + i * 25))

        elif self.app == "terminal":
            for i, line in enumerate(self.term[-12:]):
                screen.blit(font.render(line, True, GREEN), (r.x + 10, r.y + 10 + i * 20))
            screen.blit(font.render(">_", True, WHITE), (r.x + 10, r.bottom - 25))

        elif self.app == "files":
            screen.blit(font.render("home/", True, WHITE), (r.x + 10, r.y + 10))
            for i, f in enumerate(fake_fs["home"]):
                screen.blit(font.render("📄 " + f, True, WHITE), (r.x + 10, r.y + 40 + i * 22))

        elif self.app == "task":
            screen.blit(font.render("TASKS:", True, WHITE), (r.x + 10, r.y + 10))
            for i, w in enumerate(windows):
                screen.blit(font.render(f"{i}: {w.title}", True, ACCENT), (r.x + 10, r.y + 40 + i * 20))

        elif self.app == "snake":
            self.snake.draw(r)

    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(e.pos):
                self.drag = True
                mx, my = e.pos
                self.offset = (mx - self.rect.x, my - self.rect.y)

        if e.type == pygame.MOUSEBUTTONUP:
            self.drag = False

        if e.type == pygame.MOUSEMOTION and self.drag:
            mx, my = e.pos
            self.rect.x = mx - self.offset[0]
            self.rect.y = my - self.offset[1]

    def key(self, e):
        if self.app == "text":
            if e.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += e.unicode

        if self.app == "terminal":
            if e.key == pygame.K_RETURN:
                self.run()
            elif e.key == pygame.K_BACKSPACE:
                self.term[-1] = self.term[-1][:-1]
            else:
                self.term[-1] += e.unicode

    def run(self):
        cmd = self.term[-1].replace("> ", "")
        self.term.append("> " + cmd)

        if cmd == "help":
            self.term.append("help / ls / snake / clear")
        elif cmd == "ls":
            self.term.append(str(fake_fs))
        elif cmd == "snake":
            open_app("snake")
        elif cmd == "clear":
            self.term = ["> "]
        else:
            self.term.append("unknown")


# ---------------- SNAKE ----------------
class Snake:
    def __init__(self):
        self.body = [(5, 5)]
        self.dir = (1, 0)
        self.food = (10, 10)
        self.tick = 0

    def update(self):
        self.tick += 1
        if self.tick % 10 != 0:
            return

        head = self.body[0]
        new = (head[0] + self.dir[0], head[1] + self.dir[1])
        self.body.insert(0, new)

        if new == self.food:
            self.food = (random.randint(1, 20), random.randint(1, 15))
        else:
            self.body.pop()

    def draw(self, r):
        self.update()
        cell = 15

        for b in self.body:
            pygame.draw.rect(screen, GREEN, (r.x + b[0]*cell, r.y + b[1]*cell, 12, 12))

        pygame.draw.rect(screen, RED, (r.x + self.food[0]*cell, r.y + self.food[1]*cell, 12, 12))


# ---------------- ICONS ----------------
class Icon:
    def __init__(self, x, y, name, app):
        self.rect = pygame.Rect(x, y, 70, 50)
        self.name = name
        self.app = app

    def draw(self):
        pygame.draw.rect(screen, (40, 45, 60), self.rect, border_radius=6)
        screen.blit(font.render(self.name, True, WHITE), (self.rect.x, self.rect.y + 55))

    def click(self, pos):
        if self.rect.collidepoint(pos):
            open_app(self.app)


icons = [
    Icon(40, 40, "Text", "text"),
    Icon(40, 120, "Term", "terminal"),
    Icon(40, 200, "Snake", "snake"),
    Icon(40, 280, "Files", "files"),
    Icon(40, 360, "Task", "task"),
]


# ---------------- APPS ----------------
def open_app(name):
    if name == "text":
        windows.append(Window(200, 150, 400, 300, "Text Editor", "text"))
    if name == "terminal":
        windows.append(Window(200, 200, 500, 300, "Terminal", "terminal"))
    if name == "snake":
        windows.append(Window(250, 150, 350, 300, "Snake", "snake"))
    if name == "files":
        windows.append(Window(250, 150, 350, 250, "File Explorer", "files"))
    if name == "task":
        windows.append(Window(250, 150, 350, 250, "Task Manager", "task"))


# ---------------- UI ----------------
def draw_taskbar():
    pygame.draw.rect(screen, (20, 20, 30), (0, H - 40, W, 40))

    pygame.draw.rect(screen, ACCENT, (10, H - 34, 90, 28), border_radius=6)
    screen.blit(font.render("START", True, (0, 0, 0)), (25, H - 28))

    t = time.strftime("%H:%M:%S")
    screen.blit(font.render(t, True, WHITE), (W - 110, H - 28))


def draw_start_menu():
    menu = pygame.Rect(10, H - 240, 220, 200)
    pygame.draw.rect(screen, (35, 38, 55), menu, border_radius=8)

    items = ["Text", "Terminal", "Snake", "Files", "Task", "Shutdown"]

    for i, it in enumerate(items):
        screen.blit(font.render(it, True, WHITE), (menu.x + 15, menu.y + 15 + i * 25))


def boot_screen():
    screen.fill((0, 0, 0))
    t = time.time() - boot_start
    screen.blit(big.render("BOOTING NEON OS", True, ACCENT), (W//2 - 180, H//2))
    screen.blit(font.render(f"loading {int(t*30)}%", True, WHITE), (W//2 - 80, H//2 + 50))


# ---------------- LOOP ----------------
running = True

while running:
    screen.fill(BG)

    # boot
    if not boot_done:
        boot_screen()
        if time.time() - boot_start > 3:
            boot_done = True
        pygame.display.flip()
        clock.tick(60)
        continue

    # shutdown
    if shutdown:
        screen.fill((0, 0, 0))
        screen.blit(big.render("SHUTTING DOWN...", True, ACCENT), (W//2 - 200, H//2))
        pygame.display.flip()
        pygame.time.wait(1500)
        break

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if e.type == pygame.MOUSEBUTTONDOWN:
            mx, my = e.pos

            # start button
            if 10 <= mx <= 100 and H - 34 <= my <= H - 6:
                start_menu = not start_menu

            # icons
            for i in icons:
                i.click(e.pos)

            # start menu
            if start_menu:
                menu = pygame.Rect(10, H - 240, 220, 200)
                if menu.collidepoint(e.pos):
                    idx = (my - menu.y) // 25
                    if idx == 0: open_app("text")
                    if idx == 1: open_app("terminal")
                    if idx == 2: open_app("snake")
                    if idx == 3: open_app("files")
                    if idx == 4: open_app("task")
                    if idx == 5: shutdown = True

        if e.type == pygame.KEYDOWN:
            if windows:
                windows[-1].key(e)

        for w in windows:
            w.event(e)

    # draw desktop
    for i in icons:
        i.draw()

    for w in windows:
        w.draw()

    draw_taskbar()

    if start_menu:
        draw_start_menu()

    # CRT scanlines
    for y in range(0, H, 4):
        pygame.draw.line(screen, (0, 0, 0), (0, y), (W, y), 1)

    # cursor
    mx, my = pygame.mouse.get_pos()
    pygame.draw.circle(screen, WHITE, (mx, my), 3)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
