"""Servidor de teste. Aceita o subconjunto MQTT 3.1.1 usado por Monitor.html."""
import asyncio
from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

clientes = {}

async def atender(ws):
    clientes[ws] = set()
    try:
        async for pacote in ws:
            tipo = pacote[0] >> 4
            i = 1
            while pacote[i] & 128:
                i += 1
            dados = pacote[i + 1:]
            if tipo == 1:
                await ws.send(bytes([32, 2, 0, 0]))
            elif tipo == 8:
                tamanho = int.from_bytes(dados[2:4], 'big')
                clientes[ws].add(dados[4:4+tamanho])
                await ws.send(bytes([144, 3]) + dados[:2] + bytes([0]))
            elif tipo == 3:
                tamanho = int.from_bytes(dados[:2], 'big')
                topico = dados[2:2+tamanho]
                for destino, inscritos in list(clientes.items()):
                    if topico in inscritos:
                        await destino.send(pacote)
            elif tipo == 12:
                await ws.send(bytes([208, 0]))
    except ConnectionClosed:
        pass
    finally:
        clientes.pop(ws, None)

async def main():
    async with serve(atender, '127.0.0.1', 8765, subprotocols=['mqtt']):
        await asyncio.Future()

if __name__ == '__main__':
    asyncio.run(main())
