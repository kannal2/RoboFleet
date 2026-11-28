
import socket
import json
import time
import random

HOST = "127.0.0.1"
PORT = 5001

robots = [
    {"robot_id": "RB-001", "battery": 95, "temperature": 35, "speed": 4.5},
    {"robot_id": "RB-002", "battery": 18, "temperature": 42, "speed": 2.1},
    {"robot_id": "RB-004", "battery": 78, "temperature": 32, "speed": 3.8},
    {"robot_id": "RB-005", "battery": 65, "temperature": 38, "speed": 3.2}
]

while True:
    for robot in robots:

        robot["battery"] = round(
            max(0, min(100, robot["battery"] + random.uniform(-0.2, 0.2))),
            1
        )

        robot["temperature"] = round(
            robot["temperature"] + random.uniform(-0.5, 0.5), 1
        )

        robot["speed"] = round(random.uniform(2, 5), 2)

        try:
            client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client.connect((HOST, PORT))

            message = json.dumps(robot) + "\n"
            client.sendall(message.encode())

            client.close()

            print("Sent data:", robot)

        except Exception as e:
            print("Connection error:", e)

    time.sleep(3)

