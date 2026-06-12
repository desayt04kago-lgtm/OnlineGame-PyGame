import socket
import time

users = [] # создали список для хранения активных игроков
# Указали 1) AF_INET - c каким сеймеством ip нужно работать 2) SOCK_STREAM - Тип общения: двухсторонний, и туда и сюда
main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM) # применили основные настройки для работы.
# SOL_SOCKET - тип доступа, чем выше уровень - тем больше возможностей SO_REUSEADDR - переиспользвание ip, чтобы можно перезаходить
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
main_socket.bind(('127.0.0.1', 51889)) # установили адрес и порт сервера, чтобы клиент понимал куда подключиться
main_socket.setblocking(False) # аналог mainloop. Чтобы после первого соединения сервер не закрыл соединение
main_socket.listen(5) # указали, сколько клиентов могут подключатся одновременно

while True: # беск. цикл который будет принимать подключения
    try:
        #print('[Waiting for connection]')
        new_socket, addr = main_socket.accept() # принимаем данные о клиенте ($$$$, ip и port)
        print('[Connected]')
        users.append(new_socket)  # засунули данные про сокет игрока в список, чтобы обмениться текстовыми данными
    except BlockingIOError:
        pass # в случае ошибки ничего не делать
    for player_socket in users: # перебрали всех активных игроков
        try:
            text = player_socket.recv(1024).decode() # достаём сообщение которое игрок ВОЗМОЖНО нам отправил
            print(f'[MESSAGE] - {text}')
        except BlockingIOError:
            pass
    time.sleep(0.010)