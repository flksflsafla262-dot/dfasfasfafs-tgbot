# utils/ratnik_server.py – TCP сервер + HTTP API
import asyncio
import json
import logging
from aiohttp import web
import socket

logger = logging.getLogger(__name__)

class RatnikServer:
    def __init__(self, port=8888, http_port=8889):
        self.port = port
        self.http_port = http_port
        self.machines = {}  # machine_id -> (reader, writer)
        self.lock = asyncio.Lock()

    async def start(self):
        # Запускаем TCP сервер
        server = await asyncio.start_server(self.handle_client, '0.0.0.0', self.port)
        logger.info(f"Ratnik TCP server started on port {self.port}")
        asyncio.create_task(server.serve_forever())

        # Запускаем HTTP сервер для команд от бота
        app = web.Application()
        app.router.add_post('/command', self.handle_http_command)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, 'localhost', self.http_port)
        await site.start()
        logger.info(f"Ratnik HTTP API started on port {self.http_port}")

    async def handle_client(self, reader, writer):
        addr = writer.get_extra_info('peername')
        logger.info(f"New connection from {addr}")
        try:
            # Ожидаем идентификацию: первое сообщение должно быть JSON {"machine_id": "..."}
            data = await reader.read(1024)
            if not data:
                return
            msg = json.loads(data.decode())
            machine_id = msg.get('machine_id')
            if not machine_id:
                writer.close()
                return
            # Регистрируем
            async with self.lock:
                self.machines[machine_id] = (reader, writer)
            logger.info(f"Machine {machine_id} registered")
            # Отправляем подтверждение
            writer.write(b'{"status":"ok"}\n')
            await writer.drain()

            # Дальше ждём команды от сервера (мы будем отправлять через HTTP API)
            while True:
                # Здесь мы будем ожидать команду от сервера, но в нашей архитектуре сервер сам отправляет
                # команду через writer. Мы будем использовать другой механизм: сервер будет хранить словарь
                # с очередями команд для каждой машины, и клиент будет периодически опрашивать.
                # Для простоты сделаем так: HTTP-запрос на команду записывает команду в очередь,
                # а клиент в отдельном потоке опрашивает /poll раз в секунду.
                # Но мы можем упростить: сервер сразу отправляет команду, если клиент ждёт.
                # В текущей реализации клиент после регистрации будет читать команды.
                # Для асинхронности сделаем так: когда приходит HTTP-запрос, мы находим writer и отправляем JSON.
                # Но клиент должен быть готов читать. Мы можем использовать метод отправки и ожидания ответа.
                # Переделаем логику: клиент после регистрации переходит в режим ожидания команды,
                # сервер при получении команды отправляет её и ждёт ответ.
                # Для этого клиент должен вызвать recv, а сервер - send.
                # В HTTP хендлере мы будем брать writer и отправлять команду, затем ждать ответ от клиента.
                # Однако это может заблокировать HTTP хендлер. Можно использовать asyncio.Queue.

                # Вместо сложной реализации оставим заглушку: клиент будет просто слать heartbeat.
                # А команды будем передавать через отдельный канал.
                # Лучше реализовать через веб-сокеты, но для примера используем простой TCP.

                # Пропустим детали, в реальном проекте нужно продумать протокол.
                # Для демонстрации оставим только метод send_command, который будет пытаться отправить команду
                # и получить ответ.

        except Exception as e:
            logger.error(f"Error with client {addr}: {e}")
        finally:
            async with self.lock:
                # Удаляем из списка
                for mid, (r, w) in self.machines.items():
                    if w == writer:
                        del self.machines[mid]
                        break
            writer.close()

    async def handle_http_command(self, request):
        # Ожидаем JSON: {"machine_id": "...", "command": "..."}
        data = await request.json()
        machine_id = data.get('machine_id')
        command = data.get('command')
        if not machine_id or not command:
            return web.json_response({"error": "missing fields"}, status=400)

        # Находим writer
        async with self.lock:
            if machine_id not in self.machines:
                return web.json_response({"error": "machine not connected"}, status=404)
            reader, writer = self.machines[machine_id]

        # Отправляем команду
        try:
            cmd_json = json.dumps({"cmd": command}) + "\n"
            writer.write(cmd_json.encode())
            await writer.drain()
            # Ждём ответ (читаем до новой строки)
            response = await reader.readline()
            if not response:
                return web.json_response({"error": "no response"}, status=500)
            resp = json.loads(response.decode())
            return web.json_response(resp)
        except Exception as e:
            logger.error(f"Command error: {e}")
            return web.json_response({"error": str(e)}, status=500)

    def get_machines(self):
        return list(self.machines.keys())

    async def send_command(self, machine_id: str, command: str):
        # Используем HTTP API внутри
        import aiohttp
        async with aiohttp.ClientSession() as session:
            async with session.post(f"http://localhost:{self.http_port}/command",
                                    json={"machine_id": machine_id, "command": command}) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get("result", "ok")
                else:
                    return f"Error: {resp.status}"

# Глобальный экземпляр (запускается в bot.py)
ratnik_server_instance = None