import socket
import time

host = 'localhost'
port = 9999
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)  # 在客户端开启心跳维护
client.connect((host, port))
print("连接成功")
while (True):

    client.send((input("?> ") + "\n").encode())
    print('send data successfully')

    time.sleep(0.1)

