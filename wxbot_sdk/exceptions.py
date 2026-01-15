"""
微信机器人SDK异常模块

定义SDK中使用的所有异常类。
"""


class WeChatBotError(Exception):
    """微信机器人SDK基础异常类"""
    pass


class APIError(WeChatBotError):
    """API请求错误"""
    
    def __init__(self, message: str, code: int = None, response: dict = None):
        """
        初始化API错误
        
        Args:
            message: 错误消息
            code: HTTP状态码或API错误码
            response: API响应内容
        """
        super().__init__(message)
        self.code = code
        self.response = response
    
    def __str__(self) -> str:
        if self.code:
            return f"APIError[{self.code}]: {super().__str__()}"
        return f"APIError: {super().__str__()}"


class ValidationError(WeChatBotError):
    """参数验证错误"""
    
    def __init__(self, message: str, field: str = None):
        """
        初始化验证错误
        
        Args:
            message: 错误消息
            field: 验证失败的字段名
        """
        super().__init__(message)
        self.field = field


class AuthenticationError(WeChatBotError):
    """认证错误"""
    pass


class NetworkError(WeChatBotError):
    """网络连接错误"""
    pass


class ResponseError(WeChatBotError):
    """响应解析错误"""

    def __init__(self, message: str, raw_response: str = None):
        """
        初始化响应错误

        Args:
            message: 错误消息
            raw_response: 原始响应内容
        """
        super().__init__(message)
        self.raw_response = raw_response


class WebhookError(WeChatBotError):
    """Webhook相关错误"""
    pass
