import pickle
import socket
import time
import random
from tkinter import *
from tkinter.messagebox import *
import pygame
import math
import threading

class Menu:
    def __init__(self, is_death_menu=False, message=""):
        self.root = Tk()
        self.root.geometry("300x500")
        self.root.title("Авторизация" if not is_death_menu else "Вы съедены!")
        self.root.resizable(False, False)
        self.root["bg"] = "sky blue"
        self.is_death_menu = is_death_menu

        if is_death_menu:
            # Меню смерти
            self.text_for_enter_label = Label(self.root, text="Вас съели!",
                                              font=("Comic Sans MS", 30, "bold"),
                                              fg="red", bg="sky blue")
            self.text_for_enter_label.pack(pady=20)

            self.info_label = Label(self.root, text=message,
                                    font=("Comic Sans MS", 16, "bold"),
                                    fg="black", bg="sky blue")
            self.info_label.pack(pady=10)

            self.enter_to_system_button = Button(self.root, text="ВОЗРОДИТЬСЯ",
                                                 font=('Comic Sans MS', 30, 'bold'),
                                                 borderwidth=0,
                                                 fg='black', bg='sky blue',
                                                 activeforeground="black",
                                                 activebackground='sky blue2',
                                                 command=self.buttonclr)
            self.enter_to_system_button.pack(pady=30)

            self.quit_button = Button(self.root, text="ВЫЙТИ",
                                      font=('Comic Sans MS', 20, 'bold'),
                                      borderwidth=0,
                                      fg='black', bg='sky blue',
                                      activeforeground="black",
                                      activebackground='sky blue2',
                                      command=self.quit_game)
            self.quit_button.pack()
        else:
            # Обычное меню входа
            self.text_for_enter_label = Label(self.root, text="Ваш никнейм: ",
                                              font=("Comic Sans MS", 30, "bold"),
                                              fg="black", bg="sky blue")
            self.text_for_enter_label.pack()

            self.login_entry = Entry(self.root, font=("Comic Sans MS", 30, "bold"),
                                     fg="black", bg="sky blue2")
            self.login_entry.pack(pady=70)

            self.enter_to_system_button = Button(self.root, text="ВОЙТИ",
                                                 font=('Comic Sans MS', 50, 'bold'),
                                                 borderwidth=0,
                                                 fg='black', bg='sky blue',
                                                 activeforeground="black",
                                                 activebackground='sky blue2',
                                                 command=self.buttonclr)
            self.enter_to_system_button.pack()

        self.root.mainloop()

    def random_color(self):
        return f"{random.randint(50, 255)}, {random.randint(50, 255)}, {random.randint(50, 255)}"

    def buttonclr(self):
        if self.is_death_menu:
            self.player_name = self.player_name if hasattr(self, 'player_name') else "Player"
            self.player_color = self.random_color()
            self.root.destroy()
        else:
            name = self.login_entry.get().strip()
            if name == "":
                showwarning(title="Предупреждение!", message="Вы не ввели никнейм")
            elif len(name) > 10:
                showwarning(title="Предупреждение!", message="Никнейм превышает 10 символов")
            else:
                self.player_name = name
                self.player_color = self.random_color()
                self.root.destroy()

    def quit_game(self):

        self.root.destroy()
        exit()

    def send_date(self, socket):
        date = f"date:{self.player_name}|{self.player_color}"
        socket.send(date.encode())

# Функция для показа меню смерти в отдельном потоке
def show_death_menu(message):
    death_menu = Menu(is_death_menu=True, message=message)
    return death_menu.player_name, death_menu.player_color

# Основная часть
menu = Menu()
name = menu.player_name
player_color = menu.player_color

WIDTH_FIELD, HEIGHT_FIELD = 4000, 4000
WIDTH = 800
HEIGHT = 600
FPS = 60

ball_x = WIDTH_FIELD // 2
ball_y = HEIGHT_FIELD // 2
player_size = 20

foods = []
players_list = []
is_alive = True

def draw_players(camera_x, camera_y):
    for p in players_list:
        try:
            screen_x = int(p['x'] - camera_x)
            screen_y = int(p['y'] - camera_y)
            radius = p['radius']
            color = p['color']

            pygame.draw.circle(screen, color, (screen_x, screen_y), radius)

            font_style = pygame.font.SysFont("comic sans", 16)
            text = font_style.render(p['nick'], True, (0, 0, 0))
            screen.blit(text, (screen_x - radius * (len(p['nick']) / 15), screen_y - radius * 1.5))
        except Exception as e:
            print(f"Error drawing player {p.get('nick')}: {e}")

def draw_foods(camera_x, camera_y):
    for food in foods:
        try:
            screen_x = int(food['x'] - camera_x)
            screen_y = int(food['y'] - camera_y)
            if -50 < screen_x < WIDTH + 50 and -50 < screen_y < HEIGHT + 50:
                # ИСПРАВЛЕНО: правильный синтаксис
                pygame.draw.circle(screen, food['color'], (screen_x, screen_y), food['radius'])
        except Exception as e:
            print(f"Error drawing food: {e}")

def send_data(speed_x, speed_y):
    try:
        main_socket.send(f"{speed_x},{speed_y}".encode())
    except Exception as e:
        print(f"Error sending data: {e}")

# Подключение к серверу
try:
    main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    main_socket.connect(('26.251.90.186', 9999))
    menu.send_date(main_socket)
except Exception as e:
    print(f"Ошибка подключения к серверу: {e}")
    exit()

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Agar.io")
clock = pygame.time.Clock()

buffer = b""
old_speed = (0, 0)
run = True
death_message = ""

while run:
    clock.tick(FPS)
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            run = False

    if not is_alive:
        # Если игрок мертв, показываем меню смерти
        name, player_color = show_death_menu(death_message)
        is_alive = True
        death_message = ""
        # Отправляем новые данные на сервер
        try:
            menu.send_date(main_socket)
        except:
            pass
        continue

    camera_x = ball_x - WIDTH // 2
    camera_y = ball_y - HEIGHT // 2

    # Отправка скорости
    if pygame.mouse.get_focused():
        x_mouse, y_mouse = pygame.mouse.get_pos()
        world_x, world_y = x_mouse + camera_x, y_mouse + camera_y
        speed_x, speed_y = world_x - ball_x, world_y - ball_y

        lenv = math.sqrt(speed_x ** 2 + speed_y ** 2)
        if lenv < 10:
            speed_x, speed_y = 0, 0
        else:
            speed_x = speed_x / lenv * 5
            speed_y = speed_y / lenv * 5

        if (speed_x, speed_y) != old_speed:
            old_speed = (speed_x, speed_y)
            send_data(speed_x, speed_y)

    # Получение данных от сервера
    try:
        main_socket.setblocking(False)
        while True:
            try:
                data = main_socket.recv(4096)
                if not data:
                    break
                buffer += data
            except BlockingIOError:
                break
                end_marker = b"end"
        while end_marker in buffer:
            end_idx = buffer.index(end_marker)
            pickle_data = buffer[:end_idx]
            buffer = buffer[end_idx

+ len(end_marker):]

            try:
                received_data = pickle.loads(pickle_data)
                if isinstance(received_data, dict):
                    foods = received_data.get("foods", [])
                    players_list = received_data.get("players", [])

                    # Проверяем, жив ли наш игрок
                    player_found = False
                    for p in players_list:
                        if p['nick'] == name:
                            player_size = p['radius']
                            ball_x = p['x']
                            ball_y = p['y']
                            player_found = True
                            break

                    # Если игрок не найден - он был съеден
                    if not player_found and is_alive:
                        is_alive = False
                        death_message = f"Вас съел игрок с размером {max([p['radius'] for p in players_list]) if players_list else 0}!"
                        print("Вы были съедены!")

            except pickle.UnpicklingError as e:
                print(f"Ошибка распаковки данных: {e}")
            except Exception as e:
                print(f"Ошибка обработки данных: {e}")

    except ConnectionError:
        print("Соединение с сервером потеряно")
        run = False
    except Exception as e:
        print(f"Socket error: {e}")
        run = False

    # Отрисовка
    screen.fill('white')
    draw_foods(camera_x, camera_y)
    draw_players(camera_x, camera_y)

    # Отображение информации
    font = pygame.font.SysFont("comic sans", 20)
    score_text = font.render(f"Size: {player_size}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))

    # Отображение статуса игроков
    status_text = font.render(f"Players online: {len(players_list)}", True, (0, 0, 0))
    screen.blit(status_text, (10, 40))

    pygame.display.flip()

main_socket.close()
pygame.quit()

