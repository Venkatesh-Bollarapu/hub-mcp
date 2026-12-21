from langchain.mcp import MCPAdapter
import asyncio

tools = []
SERVERS = {
    "hub_mcp":{
        "transport":"stdio",
        "command":"/home/user/mcp/venv/bin/python",
        "args":[
            "server.py"
            ],
        "cwd":"/home/user/mcp/hub_mcp"
    }
}

async def main():
    client = await MCPAdapter(SERVERS)
    tools = await client.list_tools()
    print(tools)


asyncio.run(main())
if __name__ == "__main__":
    asyncio.run(main())