import socket
import time

main_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
main_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
main_socket.connect(('127.0.0.1', 51889))

while True:
    message = input()
    main_socket.send(message.encode('utf-8'))