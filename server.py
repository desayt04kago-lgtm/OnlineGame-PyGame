import socket
import time
import pickle
import random
import pygame
import math
import json

from database import LocalPlayer, Users
from database import merge_new_player, get_user_by_address, delete_user_by_id, update_user_color, update_user_name

pygame.init()

FPS = 60
WIDTH_FIELD, HEIGHT_FIELD = 4000, 4000
WIDTH_WINDOW, HEIGHT_WINDOW = 800, 600
FOOD_COUNT = 150
window = pygame.display.set_mode((WIDTH_WINDOW, HEIGHT_WINDOW))
pygame.display.set_caption("SERVER")
clock = pygame.time.Clock()

users = {}
foods = []
main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
main_socket.bind(('', 9999))
main_socket.setblocking(False)
main_socket.listen(5)


class BallFood:
    def __init__(self, x, y, radius):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = self.random_color()

    def draw_ball(self, window):
        screen_x = self.x * WIDTH_WINDOW / WIDTH_FIELD
        screen_y = self.y * HEIGHT_WINDOW / HEIGHT_FIELD
        server_radius = max(2, int(self.radius * WIDTH_WINDOW / WIDTH_FIELD))
        # ИСПРАВЛЕНО: правильный синтаксис draw.circle
        pygame.draw.circle(window, self.color, (int(screen_x), int(screen_y)), server_radius)

    def random_color(self):
        return (random.randint(50, 255), random.randint(50, 255), random.randint(50, 255))

    def check_collision(self, player):
        dx = self.x - player.x
        dy = self.y - player.y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance < player.size


def draw_circle(window, x, y, radius, color):
    pygame.draw.circle(window, color, (x, y), radius)


def create_food():
    foods.clear()
    for _ in range(FOOD_COUNT):
        world_x = random.randint(50, WIDTH_FIELD - 50)
        world_y = random.randint(50, HEIGHT_FIELD - 50)
        radius = random.randint(5, 12)
        food = BallFood(world_x, world_y, radius)
        foods.append(food)


create_food()

server_run = True
while server_run:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            server_run = False
    window.fill("white")

    # Прием новых подключений
    try:
        new_socket, addr = main_socket.accept()
        player = Users("11", addr)
        merge_new_player(player)
        user = get_user_by_address(f'({addr[0]},{addr[1]})')
        player = LocalPlayer(user.id, user.nick, user.color, new_socket, addr, user.speed_x, user.speed_y)
        player.x = random.randint(100, WIDTH_FIELD - 100)
        player.y = random.randint(100, HEIGHT_FIELD - 100)
        player.size = 20
        users[user.id] = player
        print(f"New player connected: {user.nick}")
    except BlockingIOError:
        pass
    except Exception as error:
        print(f"Accept error: {error}")

    # Обработка данных от клиентов
    for id_user in list(users.keys()):
        try:
            users[id_user].new_socket.setblocking(False)
            try:
                data = users[id_user].new_socket.recv(4096)
                if not data:
                    print(f"Player {users[id_user].nick} disconnected cleanly")
                    users[id_user].new_socket.close()
                    del users[id_user]
                    continue

                try:
                    text = data.decode()
                    if text.startswith("date"):
                        date = text.split("|")
                        color = date[1]
                        name = date[0].split(":")[1]
                        users[id_user].nick = name
                        users[id_user].color = tuple(map(int, color.split(",")))
                        update_user_name(users[id_user].id, users[id_user].nick)
                        update_user_color(users[id_user].id, users[id_user].color)
                    elif ',' in text:
                        parts = text.split(',')
                        if len(parts) >= 2:
                            users[id_user].speed_x = float(parts[0].strip())
                            users[id_user].speed_y = float(parts[1].strip())

                except:
                    pass

            except BlockingIOError:
                continue
            except ConnectionResetError:
                print(f"Player {users[id_user].nick} disconnected")
                try:
                    users[id_user].new_socket.close()
                except:
                    pass
                del users[id_user]
                continue

        except Exception as error:
            print(f"Error processing user {id_user}: {error}")
            try:
                users[id_user].new_socket.close()
            except:
                pass
            del users[id_user]

    # Обновление позиций и проверка съедения
    players_to_delete = []  # Список игроков для удаления

    for id_user in list(users.keys()):
        try:
            users[id_user].x += users[id_user].speed_x
            users[id_user].y += users[id_user].speed_y

            users[id_user].x = max(users[id_user].size, min(WIDTH_FIELD - users[id_user].size, users[id_user].x))
            users[id_user].y = max(users[id_user].size, min(HEIGHT_FIELD - users[id_user].size, users[id_user].y))

            # Проверка съедения еды
            for food in foods[:]:
                if food.check_collision(users[id_user]):
                    users[id_user].size += 1
                    foods.remove(food)

            # Проверка поедания других игроков
            for other_id in list(users.keys()):
                if other_id == id_user:
                    continue
                if users[id_user].check_eat_player(users[other_id]):
                    users[id_user].size += users[other_id].size // 2
                    players_to_delete.append(other_id)

        except Exception as error:
            print(f"Error updating user {id_user}: {error}")
            try:
                users[id_user].new_socket.close()
            except:
                pass
            del users[id_user]

    # Удаление съеденных игроков
    for player_id in set(players_to_delete):  # Используем set чтобы избежать дубликатов
        if player_id in users:
            try:
                users[player_id].new_socket.close()
            except:
                pass
            del users[player_id]
            print(f"Player {player_id} was eaten!")

    # Отрисовка игроков на сервере
    for id_user in list(users.keys()):
        try:
            x = users[id_user].x * WIDTH_WINDOW / WIDTH_FIELD
            y = users[id_user].y * HEIGHT_WINDOW / HEIGHT_FIELD
            radius = max(3, users[id_user].size * WIDTH_WINDOW / WIDTH_FIELD)
            draw_circle(window, int(x), int(y), int(radius), users[id_user].color)

            # Отрисовка ника на сервере
            font = pygame.font.SysFont("comic sans", 12)
            text = font.render(users[id_user].nick, True, (0, 0, 0))
            window.blit(text, (int(x - radius), int(y - radius * 1.5)))
        except Exception as error:
            print(f"Error drawing user {id_user}: {error}")

    # Респавн еды
    if len(foods) < FOOD_COUNT:
        for _ in range(FOOD_COUNT - len(foods)):
            world_x = random.randint(50, WIDTH_FIELD - 50)
            world_y = random.randint(50, HEIGHT_FIELD - 50)
            radius = random.randint(5, 12)
            foods.append(BallFood(world_x, world_y, radius))

    # Отрисовка еды на сервере
    for food in foods:
        food.draw_ball(window)

    # Сборка пакета данных для отправки
    try:
        foods_dict = [{"x": f.x, "y": f.y, "color": f.color, "radius": f.radius} for f in foods]
        player_dict = []

        for x in users.keys():
            player_dict.append({
                "x": users[x].x,
                "y": users[x].y,
                "color": users[x].color,
                "radius": users[x].size,
                "nick": users[x].nick
            })

        all_dicts = {'foods': foods_dict, 'players': player_dict}
        food_bit = pickle.dumps(all_dicts) + b"end"

        for id_user in list(users.keys()):
            try:
                users[id_user].new_socket.sendall(food_bit)
            except:
                pass
    except Exception as e:
        print(f"Error sending data: {e}")

    clock.tick(FPS)
    pygame.display.flip()

main_socket.close()
pygame.quit()
