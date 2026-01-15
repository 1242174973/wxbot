"""
微信机器人SDK - Python客户端库

提供完整的微信机器人API接口封装，支持同步和异步调用方式。

Example:
    >>> from wxbot_sdk import WeChatBot
    >>> bot = WeChatBot(base_url="http://127.0.0.1:5000")
    >>> # 同步调用
    >>> friends = bot.get_friends()
    >>> # 异步调用
    >>> async def main():
    ...     friends = await bot.async_get_friends()
"""

from .client import WeChatBot
from .async_client import AsyncWeChatBot

from .exceptions import (
    WeChatBotError,
    APIError,
    ValidationError,
    AuthenticationError,
    NetworkError,
    ResponseError,
    WebhookError
)

__version__ = "1.0.0"
__all__ = [
    "WeChatBot",
    "AsyncWeChatBot",
    "WeChatBotError",
    "APIError",
    "ValidationError",
    "AuthenticationError",
    "NetworkError",
    "ResponseError",
    "WebhookError",
]
