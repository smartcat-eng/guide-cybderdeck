import pygame
import sys
import webbrowser

pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.mouse.set_visible(False)
pygame.event.set_grab(True)
screenW, screenH = screen.get_size()

button = pygame.Rect(0,150, screenW, 75)
size = 75
start = 75
names = [("Button1", "https://howardcc.instructure.com"), ("Button2", "Nothing"), ("Button3", "Nothing"), ("Button4", "Nothing"), ("Button5", "Nothing"), ("Button6", "Nothing")]

threshold = 50
acumulated = 0

font = pygame.font.Font(None, 50)
highlight = pygame.Rect(0, 0, screenW, size)
surfaces = []

for a in names:
    surfaces.append(font.render(">  " + a[0], True, (255, 255, 255)))



idx = 0

while True:
    for event in pygame.event.get():
        select = False
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            select = True

        dx, dy = pygame.mouse.get_rel()
        acumulated += dy

        if acumulated > threshold:
            acumulated = 0;
            idx = (idx + 1) % len(surfaces)
        if acumulated < -threshold:
            acumulated = 0
            idx = (idx - 1) % len(surfaces)

    screen.fill((10, 12, 12))
    textRect = surfaces[idx].get_rect(topleft=(0, start + (size * idx)))
    highlight.centery = textRect.centery
    pygame.draw.rect(screen, (70, 192, 22), highlight)
    for i, a in enumerate(surfaces):
        screen.blit(a, (20, (start + (size * i))))
    if select:
        print("Pressed button " + str(idx + 1))
        #print("Opening " + names[idx][1])
        if list(names[idx][1])[0:5] == ['h', 't', 't', 'p', 's']:
            webbrowser.open_new(names[idx][1])
        select = False
    pygame.display.flip()