"""
微信机器人SDK异步客户端

提供异步方式的API调用接口（基于aiohttp）。
"""

import aiohttp
import asyncio
import logging
from typing import Optional, Dict, Any, List
from urllib.parse import urljoin

from .exceptions import APIError, ValidationError, NetworkError, ResponseError
from .models import (
    LoginInfo, Friend, ChatRoom, ChatRoomMember, MiniProgramCode,
    MessageResult, SystemStatus, ConfigItem, APIResponse
)
from .utils import (
    log_request, log_response, validate_required, validate_wxid,
    validate_roomid, validate_text_message, validate_list_field
)


class AsyncWeChatBot:
    """微信机器人SDK异步客户端"""
    
    def __init__(
        self,
        base_url: str = "http://127.0.0.1:5000",
        timeout: int = 30,
        headers: Optional[Dict[str, str]] = None,
        enable_logging: bool = True
    ):
        """
        初始化微信机器人异步客户端
        
        Args:
            base_url: API基础URL
            timeout: 请求超时时间（秒）
            headers: 自定义请求头
            enable_logging: 是否启用日志记录
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.headers = headers or {}
        self.enable_logging = enable_logging
        self._session: Optional[aiohttp.ClientSession] = None
        
        if enable_logging:
            self.logger = logging.getLogger("wxbot_sdk")
        else:
            self.logger = logging.getLogger("wxbot_sdk_null")
            self.logger.setLevel(logging.CRITICAL)
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """
        获取或创建aiohttp会话
        
        Returns:
            aiohttp.ClientSession: HTTP会话对象
        """
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                headers=self.headers,
                timeout=self.timeout
            )
        return self._session
    
    async def close(self):
        """关闭HTTP会话"""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.close()
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        发起异步HTTP请求
        
        Args:
            method: HTTP方法 (GET, POST, PUT, DELETE)
            endpoint: API端点路径
            params: 查询参数
            data: 请求体数据
        
        Returns:
            响应JSON数据
        
        Raises:
            NetworkError: 网络连接错误
            APIError: API请求错误
            ResponseError: 响应解析错误
        """
        url = urljoin(self.base_url, endpoint)
        session = await self._get_session()
        
        if self.enable_logging:
            log_request(method, url, params, data)
        
        try:
            async with session.request(
                method=method,
                url=url,
                params=params,
                json=data
            ) as response:
                if self.enable_logging:
                    log_response(method, url, response.status, 0)
                
                response.raise_for_status()
                
                try:
                    result = await response.json()
                except aiohttp.ContentTypeError as e:
                    text = await response.text()
                    raise ResponseError(
                        f"无法解析JSON响应: {str(e)}",
                        raw_response=text
                    )
                
                # 检查API返回的状态
                if isinstance(result, dict) and result.get("code") not in [0, None]:
                    raise APIError(
                        result.get("message", "API请求失败"),
                        code=result.get("code"),
                        response=result
                    )
                
                return result
                
        except asyncio.TimeoutError:
            raise NetworkError(f"请求超时: {method} {url}")
        except aiohttp.ClientConnectorError:
            raise NetworkError(f"网络连接失败: {method} {url}")
        except aiohttp.ClientResponseError as e:
            raise APIError(
                f"HTTP错误: {e.status}",
                code=e.status
            )
        except aiohttp.ClientError as e:
            raise NetworkError(f"请求异常: {str(e)}")
    
    # ==================== 用户登录信息 ====================
    
    async def get_current_login_info(self) -> LoginInfo:
        """
        获取当前登录信息
        
        Returns:
            LoginInfo: 登录信息对象
        
        Example:
            >>> info = await bot.get_current_login_info()
            >>> print(f"登录状态: {info.login_status}")
        """
        self.logger.info("获取当前登录信息")
        response = await self._make_request("GET", "/api/wechat/current-login-info")
        return LoginInfo.from_dict(response.get("data", {}))
    
    # ==================== 系统配置 ====================
    
    async def get_config(self) -> Dict[str, Any]:
        """
        查询完整配置
        
        Returns:
            Dict: 系统全部配置项
        
        Example:
            >>> config = await bot.get_config()
            >>> print(config)
        """
        self.logger.info("查询完整配置")
        response = await self._make_request("GET", "/api/wechat/config")
        return response.get("data", {})
    
    async def create_config(self, config: Dict[str, Any]) -> bool:
        """
        创建配置
        
        Args:
            config: 配置内容字典
        
        Returns:
            bool: 操作是否成功
        
        Example:
            >>> success = await bot.create_config({"key": "value"})
        """
        validate_required(config, "config")
        self.logger.info(f"创建配置: {config.keys()}")
        response = await self._make_request("POST", "/api/wechat/config", data=config)
        return response.get("success", True)
    
    async def update_config(self, config: Dict[str, Any]) -> bool:
        """
        更新配置
        
        Args:
            config: 新配置内容字典
        
        Returns:
            bool: 操作是否成功
        
        Example:
            >>> success = await bot.update_config({"key": "new_value"})
        """
        validate_required(config, "config")
        self.logger.info(f"更新配置: {config.keys()}")
        response = await self._make_request("POST", "/api/wechat/config", data=config)
        return response.get("success", True)
    
    async def get_config_item(self, key: str) -> Any:
        """
        查询指定配置项
        
        Args:
            key: 配置项名
        
        Returns:
            配置值
        
        Example:
            >>> value = await bot.get_config_item("auto_reply")
        """
        validate_required(key, "key")
        self.logger.info(f"查询配置项: {key}")
        response = await self._make_request("GET", f"/api/wechat/config/{key}")
        return response.get("data")
    
    async def update_config_item(self, key: str, value: Any) -> bool:
        """
        更新指定配置项
        
        Args:
            key: 配置项名
            value: 新值
        
        Returns:
            bool: 操作是否成功
        
        Example:
            >>> success = await bot.update_config_item("auto_reply", True)
        """
        validate_required(key, "key")
        self.logger.info(f"更新配置项: {key}")
        response = await self._make_request(
            "POST",
            f"/api/wechat/config/{key}",
            data={"value": value}
        )
        return response.get("success", True)
    
    # ==================== 联系人和群组 ====================
    
    async def get_friends(self) -> List[Friend]:
        """
        获取好友列表
        
        Returns:
            List[Friend]: 好友列表
        
        Example:
            >>> friends = await bot.get_friends()
            >>> for friend in friends:
            ...     print(f"{friend.nickname} - {friend.wxid}")
        """
        self.logger.info("获取好友列表")
        response = await self._make_request("GET", "/api/wechat/friends")
        friends_data = response.get("data", [])
        return [Friend.from_dict(f) for f in friends_data]
    
    async def get_friend_info(self, wxid: str) -> Friend:
        """
        查询指定好友信息
        
        Args:
            wxid: 好友微信ID
        
        Returns:
            Friend: 好友详细信息
        
        Example:
            >>> friend = await bot.get_friend_info("wxid_xxx")
            >>> print(friend.nickname)
        """
        validate_wxid(wxid)
        self.logger.info(f"查询好友信息: {wxid}")
        response = await self._make_request("GET", f"/api/wechat/friend/{wxid}")
        return Friend.from_dict(response.get("data", {}))
    
    async def get_chatrooms(self) -> List[ChatRoom]:
        """
        获取群列表
        
        Returns:
            List[ChatRoom]: 群聊列表
        
        Example:
            >>> rooms = await bot.get_chatrooms()
            >>> for room in rooms:
            ...     print(f"{room.room_name} ({room.member_count}人)")
        """
        self.logger.info("获取群列表")
        response = await self._make_request("GET", "/api/wechat/chatrooms")
        rooms_data = response.get("data", [])
        return [ChatRoom.from_dict(r) for r in rooms_data]
    
    async def get_chatroom_members(self, roomid: str) -> List[ChatRoomMember]:
        """
        获取群成员列表
        
        Args:
            roomid: 群ID
        
        Returns:
            List[ChatRoomMember]: 成员列表
        
        Example:
            >>> members = await bot.get_chatroom_members("xxx@chatroom")
            >>> for member in members:
            ...     print(f"{member.nickname} - 管理员: {member.is_admin}")
        """
        validate_roomid(roomid)
        self.logger.info(f"获取群成员列表: {roomid}")
        response = await self._make_request("GET", f"/api/wechat/chatroom/{roomid}/members")
        members_data = response.get("data", [])
        return [ChatRoomMember.from_dict(m) for m in members_data]
    
    async def invite_to_chatroom(self, roomid: str, wxid_list: List[str]) -> MessageResult:
        """
        邀请好友进群
        
        Args:
            roomid: 群ID
            wxid_list: 好友wxid列表
        
        Returns:
            MessageResult: 操作结果
        
        Example:
            >>> result = await bot.invite_to_chatroom("xxx@chatroom", ["wxid1", "wxid2"])
        """
        validate_roomid(roomid)
        validate_list_field(wxid_list, "wxid_list")
        for wxid in wxid_list:
            validate_wxid(wxid)
        
        self.logger.info(f"邀请好友进群: {roomid}, 成员数: {len(wxid_list)}")
        response = await self._make_request(
            "POST",
            f"/api/wechat/chatroom/{roomid}/invite",
            data={"wxid_list": wxid_list}
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    async def modify_chatroom_name(self, roomid: str, new_name: str) -> MessageResult:
        """
        修改群名称
        
        Args:
            roomid: 群ID
            new_name: 新群名
        
        Returns:
            MessageResult: 操作结果
        
        Example:
            >>> result = await bot.modify_chatroom_name("xxx@chatroom", "新群名")
        """
        validate_roomid(roomid)
        validate_required(new_name, "new_name")
        
        self.logger.info(f"修改群名称: {roomid} -> {new_name}")
        response = await self._make_request(
            "POST",
            f"/api/wechat/chatroom/{roomid}/name",
            data={"new_name": new_name}
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    # ==================== 小程序 ====================
    
    async def get_mini_program_code(self, appid: str) -> MiniProgramCode:
        """
        获取小程序code
        
        Args:
            appid: 小程序ID
        
        Returns:
            MiniProgramCode: 小程序code信息
        
        Example:
            >>> code_info = await bot.get_mini_program_code("wx1234567890")
        """
        validate_required(appid, "appid")
        self.logger.info(f"获取小程序code: {appid}")
        response = await self._make_request(
            "GET",
            "/api/wechat/mini-program-code",
            params={"appid": appid}
        )
        return MiniProgramCode.from_dict(response.get("data", {}))
    
    # ==================== 消息 ====================
    
    async def send_text(self, to_wxid: str, content: str) -> MessageResult:
        """
        发送普通文本消息
        
        Args:
            to_wxid: 接收人wxid
            content: 消息内容
        
        Returns:
            MessageResult: 发送结果
        
        Example:
            >>> result = await bot.send_text("wxid_xxx", "你好")
        """
        validate_wxid(to_wxid)
        validate_text_message(content)
        
        self.logger.info(f"发送文本消息: {to_wxid} -> {content[:50]}...")
        response = await self._make_request(
            "POST",
            "/api/wechat/send-text",
            data={"to_wxid": to_wxid, "content": content}
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    async def send_at_text(
        self,
        roomid: str,
        at_wxid: str,
        content: str
    ) -> MessageResult:
        """
        发送群聊@文本消息
        
        Args:
            roomid: 群ID
            at_wxid: 被@人wxid
            content: 消息内容
        
        Returns:
            MessageResult: 发送结果
        
        Example:
            >>> result = await bot.send_at_text("xxx@chatroom", "wxid_xxx", "你好")
        """
        validate_roomid(roomid)
        validate_wxid(at_wxid)
        validate_text_message(content)
        
        self.logger.info(
            f"发送群聊@消息: {roomid} @{at_wxid} -> {content[:50]}..."
        )
        response = await self._make_request(
            "POST",
            "/api/wechat/send-at-text",
            data={"roomid": roomid, "at_wxid": at_wxid, "content": content}
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    async def send_image(
        self,
        to_wxid: str,
        image_data: str,
        is_base64: bool = False
    ) -> MessageResult:
        """
        发送图片消息
        
        Args:
            to_wxid: 接收人wxid
            image_data: 图片URL或Base64编码
            is_base64: 是否为Base64编码
        
        Returns:
            MessageResult: 发送结果
        
        Example:
            >>> result = await bot.send_image("wxid_xxx", "https://example.com/image.jpg")
            >>> result = await bot.send_image("wxid_xxx", base64_string, is_base64=True)
        """
        validate_wxid(to_wxid)
        validate_required(image_data, "image_data")
        
        self.logger.info(f"发送图片消息: {to_wxid}, Base64: {is_base64}")
        response = await self._make_request(
            "POST",
            "/api/wechat/send-image",
            data={
                "to_wxid": to_wxid,
                "image_data": image_data,
                "is_base64": is_base64
            }
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    async def send_file(
        self,
        to_wxid: str,
        file_data: str,
        is_base64: bool = False,
        filename: Optional[str] = None
    ) -> MessageResult:
        """
        发送文件消息
        
        Args:
            to_wxid: 接收人wxid
            file_data: 文件URL或Base64编码
            is_base64: 是否为Base64编码
            filename: 文件名（可选）
        
        Returns:
            MessageResult: 发送结果
        
        Example:
            >>> result = await bot.send_file("wxid_xxx", "https://example.com/file.pdf")
            >>> result = await bot.send_file("wxid_xxx", base64_string, is_base64=True, filename="doc.pdf")
        """
        validate_wxid(to_wxid)
        validate_required(file_data, "file_data")
        
        data = {"to_wxid": to_wxid, "file_data": file_data, "is_base64": is_base64}
        if filename:
            data["filename"] = filename
        
        self.logger.info(f"发送文件消息: {to_wxid}, Base64: {is_base64}")
        response = await self._make_request("POST", "/api/wechat/send-file", data=data)
        return MessageResult.from_dict(response.get("data", {}))
    
    async def send_card(self, to_wxid: str, card_wxid: str) -> MessageResult:
        """
        发送名片消息
        
        Args:
            to_wxid: 接收人wxid
            card_wxid: 名片用户wxid
        
        Returns:
            MessageResult: 发送结果
        
        Example:
            >>> result = await bot.send_card("wxid_xxx", "wxid_card")
        """
        validate_wxid(to_wxid)
        validate_wxid(card_wxid)
        
        self.logger.info(f"发送名片消息: {to_wxid} -> {card_wxid}")
        response = await self._make_request(
            "POST",
            "/api/wechat/send-card",
            data={"to_wxid": to_wxid, "card_wxid": card_wxid}
        )
        return MessageResult.from_dict(response.get("data", {}))
    
    async def message_to_text(self, msgid: str) -> str:
        """
        消息转文本
        
        Args:
            msgid: 消息ID
        
        Returns:
            str: 转换后的文本内容
        
        Example:
            >>> text = await bot.message_to_text("msgid_xxx")
            >>> print(text)
        """
        validate_required(msgid, "msgid")
        self.logger.info(f"消息转文本: {msgid}")
        response = await self._make_request(
            "GET",
            "/api/wechat/message-to-text",
            params={"msgid": msgid}
        )
        return response.get("data", {}).get("text", "")
    
    # ==================== 系统状态 ====================
    
    async def get_status(self) -> SystemStatus:
        """
        检查微信服务状态
        
        Returns:
            SystemStatus: 系统状态对象
        
        Example:
            >>> status = await bot.get_status()
            >>> print(f"服务运行: {status.service_running}")
        """
        self.logger.info("检查微信服务状态")
        response = await self._make_request("GET", "/api/wechat/status")
        return SystemStatus.from_dict(response.get("data", {}))
    
    async def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            bool: 服务是否健康
        
        Example:
            >>> if await bot.health_check():
            ...     print("服务正常")
        """
        self.logger.info("健康检查")
        response = await self._make_request("GET", "/api/health")
        return response.get("success", response.get("code", 0) == 0)
