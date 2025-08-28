import asyncio
from asyncio import StreamReader, StreamWriter

import structlog
from marshmallow.exceptions import MarshmallowError

from blockchain.messages import BaseSchema
from blockchain.utils import get_external_ip

logger = structlog.getLogger()

class Server:
    def __init__(self, blockchain, connection_pool, p2p_protocol=None):
        self.blockchain = blockchain
        self.connection_pool = connection_pool
        self.p2p_protocol = p2p_protocol
        self.external_ip = None
        self.external_port = None

        if not (blockchain and connection_pool):
            logger.error("'blockchain' and 'connection_pool' must be instantiated")
            raise Exception("Could not start")

    async def get_external_ip(self):
        self.external_ip = await get_external_ip()

    async def handle_connection(self, reader: StreamReader, writer: StreamWriter):
        try:
            while True:
                data = await reader.readuntil(b"\n")
                decoded_data = data.decode("utf8").strip()
                
                logger.info(f"Received raw message: {decoded_data}")
                
                try:
                    message = BaseSchema().loads(decoded_data)
                    logger.info(f"Parsed message: {message}")
                except Exception as e:
                    logger.error(f"Failed to parse message: {e}", raw_message=decoded_data)
                    break

                # Set the writer address from the message metadata
                writer.address = message["meta"]["address"]
                self.connection_pool.add_peer(writer)

                # Extract the actual message payload that contains the "name" field
                actual_message = message.get("message", {})
                logger.info(f"Handling message: {actual_message}")
                
                if not actual_message or "name" not in actual_message:
                    logger.error("Message missing 'name' field", message=actual_message)
                    break

                await self.p2p_protocol.handle_message(actual_message, writer)

                await writer.drain()
                if writer.is_closing():
                    break
        except (asyncio.IncompleteReadError, ConnectionError) as e:
            logger.info(f"Connection error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        finally:
            writer.close()
            await writer.wait_closed()
            self.connection_pool.remove_peer(writer)

    async def listen(self, hostname="0.0.0.0", port=8888):
        server = await asyncio.start_server(self.handle_connection, hostname, port)
        logger.info(f"Server listening on {hostname}:{port}")

        await self.get_external_ip()
        self.external_port = port

        async with server:
            await server.serve_forever()