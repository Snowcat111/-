import pygame

def show_text(label, x, y, screen, front_size, color):
    font = pygame.font.Font(None, front_size)
    text = font.render(label, True, color)
    screen.blit(text, (x, y))