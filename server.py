import socket
import time
from database import LocalPlayer, Users
from database import merge_new_player, get_user_by_address, delete_user_by_id
import pygame
pygame.init()

FPS = 100
WIDTH_FIELD, HEIGHT_FIELD = 4000, 4000 # конст для игрового поля
WIDTH_WINDOW, HEIGHT_WINDOW = 300, 300 # конст. для окна
window = pygame.display.set_mode((WIDTH_WINDOW, HEIGHT_WINDOW))
pygame.display.set_caption("SERVER")
clock = pygame.time.Clock()


users = {} # создали словарь для хранения активных игроков
# Указали 1) AF_INET - c каким сеймеством ip нужно работать 2) SOCK_STREAM - Тип общения: двухсторонний, и туда и сюда
main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # применили основные настройки для работы.
# SOL_SOCKET - тип доступа, чем выше уровень - тем больше возможностей SO_REUSEADDR - переиспользвание ip, чтобы можно перезаходить
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
main_socket.bind(('127.0.0.1', 51889)) # установили адрес и порт сервера, чтобы клиент понимал куда подключиться
main_socket.setblocking(False) # аналог mainloop. Чтобы после первого соединения сервер не закрыл соединение
main_socket.listen(5) # указали, сколько клиентов могут подключатся одновременно

server_run = True
while server_run: # беск. цикл который будет принимать подключения
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            server_run = False


    # ЛОГИКА СЕРВЕРА
    try:
        #print('[Waiting for connection]')
        new_socket, addr = main_socket.accept() # принимаем данные о клиенте ($$$$, ip и port)
        player = Users("11", addr) # создали объект игрока
        merge_new_player(player) # запислали в таблицу
        user = get_user_by_address(f'({addr[0]},{addr[1]})') # нашли в таблице
        player = LocalPlayer(user.id, user.nick, new_socket, addr)
        users[user.id] = player # засунули данные про сокет игрока в список, чтобы обмениться текстовыми данными
        print('[Connected]')
    except BlockingIOError:
        pass # в случае ошибки ничего не делать

    for id_user in list(users.keys()): # перебрали всех активных игроков
        try:
            text = users[id_user].new_socket.recv(1024).decode() # достаём сообщение которое игрок ВОЗМОЖНО нам отправил
            print(f'[MESSAGE] - {text}')
        except Exception as error:
            print(error)
            pass
    for id_user in list(users.keys()):  # перебрали всех активных игроков
        try:
            users[id_user].new_socket.send('[Connected]'.encode())
        except Exception as error:  # если игрок отключился
            print(error)
            users[id_user].new_socket.close() # закрываем обмен данными
            del users[id_user] # удаляем из словаря
            delete_user_by_id(id_user) # удаляем из БД
    clock.tick(FPS)
    print(users)