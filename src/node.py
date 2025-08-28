import asyncio

from blockchain.blockchain import Blockchain
from blockchain.connections import ConnectionPool 
from blockchain.peers import P2PProtocol
from blockchain.server import Server

async def main():
    blockchain = Blockchain()
    connection_pool = ConnectionPool()
    
    # Create server first with None for p2p_protocol
    server = Server(blockchain, connection_pool, None)
    
    # Create p2p_protocol with server reference
    p2p_protocol = P2PProtocol(server)
    
    # Set the p2p_protocol in server
    server.p2p_protocol = p2p_protocol
    
    await server.listen()

if __name__ == "__main__":
    asyncio.run(main())