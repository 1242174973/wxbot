"""
微信机器人SDK工具模块

提供参数验证、日志记录等工具函数。
"""

import logging
from typing import Any, Optional, List
from .exceptions import ValidationError


# 配置日志
logger = logging.getLogger("wxbot_sdk")


def setup_logger(level: int = logging.INFO, log_file: Optional[str] = None) -> logging.Logger:
    """
    配置SDK日志记录器
    
    Args:
        level: 日志级别 (logging.DEBUG, logging.INFO, etc.)
        log_file: 日志文件路径（可选）
    
    Returns:
        配置好的日志记录器
    """
    logger.setLevel(level)
    
    # 创建格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器（可选）
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def validate_required(value: Any, field_name: str) -> None:
    """
    验证必填字段
    
    Args:
        value: 字段值
        field_name: 字段名
    
    Raises:
        ValidationError: 当字段为空时
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValidationError(f"字段 '{field_name}' 不能为空", field_name)


def validate_wxid(wxid: str) -> None:
    """
    验证微信ID格式
    
    Args:
        wxid: 微信ID
    
    Raises:
        ValidationError: 当wxid格式不正确时
    """
    validate_required(wxid, "wxid")
    if not isinstance(wxid, str):
        raise ValidationError("wxid 必须是字符串类型", "wxid")
    # 微信ID通常长度在6-20位之间
    if len(wxid) < 6 or len(wxid) > 50:
        raise ValidationError("wxid 长度不符合要求", "wxid")


def validate_roomid(roomid: str) -> None:
    """
    验证群ID格式
    
    Args:
        roomid: 群ID
    
    Raises:
        ValidationError: 当roomid格式不正确时
    """
    validate_required(roomid, "roomid")
    if not isinstance(roomid, str):
        raise ValidationError("roomid 必须是字符串类型", "roomid")
    # 群ID通常以@chatroom结尾
    if not roomid.endswith("@chatroom"):
        logger.warning(f"群ID格式可能不正确: {roomid}")


def validate_text_message(message: str, max_length: int = 10000) -> None:
    """
    验证文本消息
    
    Args:
        message: 消息内容
        max_length: 最大长度限制
    
    Raises:
        ValidationError: 当消息格式不正确时
    """
    validate_required(message, "message")
    if not isinstance(message, str):
        raise ValidationError("message 必须是字符串类型", "message")
    if len(message) > max_length:
        raise ValidationError(
            f"消息长度超过限制，最大 {max_length} 字符",
            "message"
        )


def validate_list_field(items: List[Any], field_name: str) -> None:
    """
    验证列表类型字段
    
    Args:
        items: 列表值
        field_name: 字段名
    
    Raises:
        ValidationError: 当字段格式不正确时
    """
    if not isinstance(items, list):
        raise ValidationError(f"字段 '{field_name}' 必须是列表类型", field_name)
    if len(items) == 0:
        raise ValidationError(f"字段 '{field_name}' 不能为空列表", field_name)


def sanitize_url(url: str) -> str:
    """
    清理和验证URL
    
    Args:
        url: 原始URL
    
    Returns:
        清理后的URL
    
    Raises:
        ValidationError: 当URL格式不正确时
    """
    validate_required(url, "url")
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        raise ValidationError("URL 必须以 http:// 或 https:// 开头", "url")
    return url


def log_request(method: str, url: str, params: dict = None, data: dict = None) -> None:
    """
    记录API请求日志
    
    Args:
        method: HTTP方法
        url: 请求URL
        params: 查询参数
        data: 请求体数据
    """
    logger.debug(f"API请求: {method} {url}")
    if params:
        logger.debug(f"查询参数: {params}")
    if data:
        # 敏感信息脱敏
        sanitized_data = data.copy()
        if 'password' in sanitized_data:
            sanitized_data['password'] = '***'
        logger.debug(f"请求体: {sanitized_data}")


def log_response(method: str, url: str, status_code: int, elapsed_time: float) -> None:
    """
    记录API响应日志
    
    Args:
        method: HTTP方法
        url: 请求URL
        status_code: HTTP状态码
        elapsed_time: 请求耗时（秒）
    """
    logger.debug(
        f"API响应: {method} {url} - 状态码: {status_code}, 耗时: {elapsed_time:.3f}s"
    )
