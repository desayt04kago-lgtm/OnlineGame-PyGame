import socket
import time
import pygame
import math

def draw_circle():
    pygame.draw.circle(screen, "red", (WIDTH / 2, HEIGHT / 2), radius, width=100)

WIDTH = 700
HEIGHT = 500
FPS = 60
radius = 50

main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
main_socket.connect(('127.0.0.1', 51889))
pygame.init()

screen = pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("Agar.io")
clock = pygame.time.Clock()
old = (0, 0)

run = True
while run:
    clock.tick(FPS)
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            run = False
    if pygame.mouse.get_focused():
        x, y = pygame.mouse.get_pos()
        vector = x - WIDTH//2, y - HEIGHT//2

        lenv = math.sqrt(vector[0] ** 2 + vector[1] ** 2)
        if lenv <= radius:
            vector = (0, 0)

        if vector != old:
            old = vector
            print(old)
            main_socket.send(f"х: {vector[0]} y: {vector[1]}".encode())
    screen.fill("sky blue")
    draw_circle()
    pygame.display.flip()
