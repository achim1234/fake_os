import pygame
import sys
import time

pygame.init()

# Screen
W, H = 1000, 650
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Fake OS Game")

clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)
big_font = pygame.font.SysFont("consolas", 28)

# Colors
BG = (18, 20, 28)
TASKBAR = (30, 30, 40)
WINDOW = (40, 44, 60)
ACCENT = (0, 200, 255)
WHITE = (220, 220, 220)
BLACK = (0, 0, 0)

# Window state
windows = []
start_menu_open = False

class Window:
    def __init__(self, x, y, w, h, title="Window"):
        self.rect = pygame.Rect(x, y, w, h)
        self.title = title
        self.dragging = False
        self.offset = (0, 0)
        self.text = ""

    def draw(self, surf):
        pygame.draw.rect(surf, WINDOW, self.rect, border_radius=6)
        pygame.draw.rect(surf, ACCENT, (self.rect.x, self.rect.y, self.rect.w, 30), border_radius=6)

        title_surf = font.render(self.title, True, BLACK)
        surf.blit(title_surf, (self.rect.x + 10, self.rect.y + 6))

        # content (simple text editor)
        if self.title == "Text Editor":
            txt = font.render(self.text[-200:], True, WHITE)
            surf.blit(txt, (self.rect.x + 10, self.rect.y + 50))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                mx, my = event.pos
                self.offset = (mx - self.rect.x, my - self.rect.y)

        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False

        if event.type == pygame.MOUSEMOTION and self.dragging:
            mx, my = event.pos
            self.rect.x = mx - self.offset[0]
            self.rect.y = my - self.offset[1]


def draw_crt_overlay():
    # scanlines
    for y in range(0, H, 4):
        pygame.draw.line(screen, (0, 0, 0), (0, y), (W, y), 1)

def draw_taskbar():
    pygame.draw.rect(screen, TASKBAR, (0, H - 40, W, 40))

    # start button
    pygame.draw.rect(screen, ACCENT, (10, H - 32, 80, 24), border_radius=4)
    screen.blit(font.render("START", True, BLACK), (20, H - 28))

    # clock
    t = time.strftime("%H:%M:%S")
    clock_surf = font.render(t, True, WHITE)
    screen.blit(clock_surf, (W - 100, H - 28))


def draw_start_menu():
    menu = pygame.Rect(10, H - 240, 200, 200)
    pygame.draw.rect(screen, (50, 55, 75), menu, border_radius=6)

    items = ["Text Editor", "About OS", "Shutdown"]
    for i, it in enumerate(items):
        txt = font.render(it, True, WHITE)
        screen.blit(txt, (menu.x + 10, menu.y + 10 + i * 30))


def open_app(name):
    if name == "Text Editor":
        windows.append(Window(200, 150, 400, 300, "Text Editor"))
    if name == "About OS":
        windows.append(Window(250, 180, 350, 200, "About OS"))


# Create initial window
windows.append(Window(100, 80, 300, 200, "Welcome"))

running = True
while running:
    screen.fill(BG)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            # start button
            if 10 <= mx <= 90 and H - 32 <= my <= H - 8:
                start_menu_open = not start_menu_open

            # start menu clicks
            if start_menu_open:
                if 10 <= mx <= 210 and H - 240 <= my <= H - 40:
                    idx = (my - (H - 240)) // 30
                    if idx == 0:
                        open_app("Text Editor")
                    elif idx == 1:
                        open_app("About OS")
                    elif idx == 2:
                        pygame.quit()
                        sys.exit()

        if event.type == pygame.KEYDOWN:
            if windows:
                # type into last window if text editor
                if windows[-1].title == "Text Editor":
                    if event.key == pygame.K_BACKSPACE:
                        windows[-1].text = windows[-1].text[:-1]
                    else:
                        windows[-1].text += event.unicode

        for w in windows:
            w.handle_event(event)

    # draw windows
    for w in windows:
        w.draw(screen)

    draw_taskbar()

    if start_menu_open:
        draw_start_menu()

    draw_crt_overlay()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
