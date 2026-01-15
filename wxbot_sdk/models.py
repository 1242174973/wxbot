"""
微信机器人SDK数据模型

定义API请求和响应的数据结构。
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime


@dataclass
class LoginInfo:
    """当前登录信息"""
    account: str
    avatar: str
    nickname: str
    wxid: str
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LoginInfo":
        """从字典创建对象"""
        return cls(
            account=data.get("account"),
            avatar=data.get("avatar"),
            nickname=data.get("nickname"),
            wxid=data.get("wxid")
        )


@dataclass
class Friend:
    """好友信息"""
    wxid: str
    nickname: str
    remark: Optional[str] = None
    avatar: Optional[str] = None
    gender: Optional[int] = None
    province: Optional[str] = None
    city: Optional[str] = None
    signature: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Friend":
        """从字典创建对象"""
        return cls(
            wxid=data.get("wxid", ""),
            nickname=data.get("nickname", ""),
            remark=data.get("remark"),
            avatar=data.get("avatar"),
            gender=data.get("gender"),
            province=data.get("province"),
            city=data.get("city"),
            signature=data.get("signature")
        )


@dataclass
class ChatRoom:
    """群聊信息"""
    roomid: str
    room_name: str
    member_count: int = 0
    owner_wxid: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChatRoom":
        """从字典创建对象"""
        return cls(
            roomid=data.get("roomid", ""),
            room_name=data.get("room_name", ""),
            member_count=data.get("member_count", 0),
            owner_wxid=data.get("owner_wxid")
        )


@dataclass
class ChatRoomMember:
    """群成员信息"""
    wxid: str
    nickname: str
    roomid: str
    is_admin: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ChatRoomMember":
        """从字典创建对象"""
        return cls(
            wxid=data.get("wxid", ""),
            nickname=data.get("nickname", ""),
            roomid=data.get("roomid", ""),
            is_admin=data.get("is_admin", False)
        )


@dataclass
class MiniProgramCode:
    """小程序Code"""
    appid: str
    code: str
    session_key: Optional[str] = None
    openid: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MiniProgramCode":
        """从字典创建对象"""
        return cls(
            appid=data.get("appid", ""),
            code=data.get("code", ""),
            session_key=data.get("session_key"),
            openid=data.get("openid")
        )


@dataclass
class MessageResult:
    """消息发送结果"""
    success: bool
    msgid: Optional[str] = None
    error_message: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageResult":
        """从字典创建对象"""
        return cls(
            success=data.get("success", False),
            msgid=data.get("msgid"),
            error_message=data.get("error_message")
        )


@dataclass
class SystemStatus:
    """系统状态"""
    client_id: int
    connected_count: int
    message: str
    running: bool
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SystemStatus":
        """从字典创建对象"""
        return cls(
            client_id=data.get("client_id"),
            connected_count=data.get("connected_count"),
            message=data.get("message"),
            running=data.get("running")
        )


@dataclass
class ConfigItem:
    """配置项"""
    key: str
    value: Any
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConfigItem":
        """从字典创建对象"""
        return cls(
            key=data.get("key", ""),
            value=data.get("value")
        )


@dataclass
class APIResponse:
    """通用API响应"""
    code: int
    message: str
    data: Any = None
    success: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "APIResponse":
        """从字典创建对象"""
        return cls(
            code=data.get("code", 0),
            message=data.get("message", ""),
            data=data.get("data"),
            success=data.get("success", data.get("code", 0) == 0)
        )


@dataclass
class WebhookEvent:
    """Webhook事件"""
    event_type: str
    timestamp: float
    data: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WebhookEvent":
        """从字典创建对象"""
        return cls(
            event_type=data.get("event_type", ""),
            timestamp=data.get("timestamp", 0),
            data=data.get("data", {})
        )
