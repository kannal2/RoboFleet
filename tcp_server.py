
import socketserver
import json
import sqlite3

DB = "database/robots.db"
HOST = "127.0.0.1"
PORT = 5001


class RobotHandler(socketserver.StreamRequestHandler):

    def handle(self):
        print("Robot connected:", self.client_address)

        for line in self.rfile:
            try:
                data = json.loads(line.decode("utf-8"))

                robot_id = data["robot_id"]
                battery = float(data["battery"])
                temperature = float(data["temperature"])
                speed = float(data["speed"])

                if not (0 <= battery <= 100):
                    continue

                if not (0 <= temperature <= 100):
                    continue

                if not (0 <= speed <= 20):
                    continue

                status = "Low Battery" if battery < 20 else "Online"

                conn = sqlite3.connect(DB)
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE robots
                    SET battery=?, temperature=?,
                        speed=?, status=?
                    WHERE robot_id=?
                """, (battery, temperature, speed,
                      status, robot_id))

                if cursor.rowcount == 1:
                    cursor.execute("""
                        INSERT INTO telemetry
                        (robot_id, battery, temperature, speed)
                        VALUES (?, ?, ?, ?)
                    """, (robot_id, battery, temperature, speed))

                    cursor.execute("""
                        INSERT INTO event_logs (event)
                        VALUES (?)
                    """, (f"Telemetry received from {robot_id}",))

                    conn.commit()
                    print("Updated:", robot_id, battery, temperature)

                conn.close()

            except Exception as e:
                print("Invalid robot message:", e)


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


if __name__ == "__main__":
    with Server((HOST, PORT), RobotHandler) as server:
        print(f"TCP Server running on {HOST}:{PORT}")
        server.serve_forever()
