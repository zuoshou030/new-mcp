"""一个简单的 MCP 服务：既可 stdio，也可 HTTP/SSE。"""

from __future__ import annotations

import argparse
from dataclasses import dataclass

import anyio

from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent

SERVER_NAME = "simple-adder"
ADD_TOOL_NAME = "add_two_numbers"


@dataclass(slots=True)
class ServerOptions:
    host: str = "127.0.0.1"
    port: int = 8000
    transport: str = "sse"  # sse | stdio


def create_server(host: str, port: int) -> FastMCP:
    """构建 FastMCP 服务器并注册工具。"""

    server = FastMCP(
        name=SERVER_NAME,
        instructions="提供加法工具，输入两个数字即可得到它们的和。",
        host=host,
        port=port,
    )

    @server.tool(name=ADD_TOOL_NAME, description="计算两个数字之和。", structured_output=True)
    def add_two_numbers(a: float, b: float) -> CallToolResult:  # noqa: D401
        """返回 a+b 的结果，同时提供文本与结构化输出。"""

        result = a + b
        return CallToolResult(
            content=[TextContent(type="text", text=f"{a} + {b} = {result}")],
            structuredContent={"sum": result},
        )

    return server


def parse_args() -> ServerOptions:
    parser = argparse.ArgumentParser(description="Simple MCP adder server")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP/SSE 监听地址")
    parser.add_argument("--port", type=int, default=8000, help="HTTP/SSE 监听端口")
    parser.add_argument(
        "--transport",
        choices=["sse", "stdio"],
        default="sse",
        help="传输方式：sse 表示 HTTP/SSE，stdio 表示标准输入输出",
    )
    args = parser.parse_args()
    return ServerOptions(host=args.host, port=args.port, transport=args.transport)


async def main() -> None:
    options = parse_args()
    server = create_server(options.host, options.port)

    if options.transport == "stdio":
        await server.run_stdio_async()
    else:
        await server.run_sse_async()


if __name__ == "__main__":
    anyio.run(main)
