"""
微信机器人SDK使用示例

演示如何使用微信机器人SDK进行各种操作。
"""

import asyncio
from wxbot_sdk import WeChatBot, AsyncWeChatBot
from wxbot_sdk.exceptions import WeChatBotError, APIError, ValidationError


def sync_example():
    """同步调用示例"""
    print("=== 同步调用示例 ===")
    
    # 初始化客户端
    bot = WeChatBot(base_url="http://127.0.0.1:5000", timeout=30)
    
    try:
        # 1. 健康检查
        print("\n1. 健康检查:")
        is_healthy = bot.health_check()
        print(f"服务健康状态: {is_healthy}")
        
        # 2. 获取系统状态
        print("\n2. 获取系统状态:")
        status = bot.get_status()
        print(f"微信已连接: {status.running}")
        print(f"微信服务: {status.message}")
        
        # 3. 获取登录信息
        print("\n3. 获取登录信息:")
        login_info = bot.get_current_login_info()
        if login_info:
            print(f"用户wxid: {login_info.wxid}")
            print(f"用户账号: {login_info.account}")
            print(f"用户昵称: {login_info.nickname}")
            print(f"用户头像: {login_info.avatar}")

        # 4. 获取好友列表
        print("\n4. 获取好友列表:")
        friends = bot.get_friends()
        print(f"好友数量: {len(friends)}")
        for friend in friends[:5]:  # 显示前5个好友
            print(f"  - {friend.nickname} ({friend.wxid})")
        
        # 5. 获取群列表
        print("\n5. 获取群列表:")
        chatrooms = bot.get_chatrooms()
        print(f"群聊数量: {len(chatrooms)}")
        for room in chatrooms[:5]:  # 显示前5个群
            print(f"  - {room.room_name} ({room.member_count}人)")
        
        # 6. 获取指定好友信息
        if friends:
            print("\n6. 获取指定好友信息:")
            friend = bot.get_friend_info(friends[0].wxid)
            print(f"昵称: {friend.nickname}")
            print(f"备注: {friend.remark}")
            print(f"签名: {friend.signature}")
        
        # 7. 获取群成员
        if chatrooms:
            print("\n7. 获取群成员:")
            members = bot.get_chatroom_members(chatrooms[0].roomid)
            print(f"群成员数量: {len(members)}")
            for member in members[:5]:
                print(f"  - {member.nickname} (管理员: {member.is_admin})")

        # 10. 发送文本消息（示例，需要真实wxid）
        print("\n10. 发送文本消息（示例）:")
        # result = bot.send_text("wxid_xxx", "这是一条测试消息")
        # print(f"发送结果: {result.success}")
        print("（实际使用时取消注释并提供真实wxid）")
        
        # 11. 发送图片消息（示例）
        print("\n11. 发送图片消息（示例）:")
        # result = bot.send_image("wxid_xxx", "https://example.com/image.jpg")
        # print(f"发送结果: {result.success}")
        print("（实际使用时取消注释并提供真实wxid和图片URL）")
        
        # 12. 发送@消息（示例）
        print("\n12. 发送群@消息（示例）:")
        # result = bot.send_at_text("xxx@chatroom", "wxid_xxx", "@你好")
        # print(f"发送结果: {result.success}")
        print("（实际使用时取消注释并提供真实群id和wxid）")
        
    except ValidationError as e:
        print(f"参数验证错误: {e}")
    except APIError as e:
        print(f"API请求错误: {e}")
    except WeChatBotError as e:
        print(f"SDK错误: {e}")



def config_example():
    """配置管理示例"""
    print("\n=== 配置管理示例 ===")
    
    bot = WeChatBot(base_url="http://127.0.0.1:5000")
    
    try:
        # 获取完整配置
        print("\n1. 获取完整配置:")
        config = bot.get_config()
        print(f"当前配置项: {list(config.keys())}")
        
        # 获取指定配置项
        print("\n2. 获取指定配置项:")
        if config:
            first_key = list(config.keys())[0]
            value = bot.get_config_item(first_key)
            print(f"{first_key} = {value}")
        
        # 更新配置项
        print("\n3. 更新配置项（示例）:")
        # success = bot.update_config_item("auto_reply", True)
        # print(f"更新结果: {success}")
        print("（实际使用时取消注释）")
        
        # 批量更新配置
        print("\n4. 批量更新配置（示例）:")
        # new_config = {
        #     "auto_reply": True,
        #     "reply_delay": 1.5
        # }
        # success = bot.update_config(new_config)
        # print(f"更新结果: {success}")
        print("（实际使用时取消注释）")
        
    except APIError as e:
        print(f"API错误: {e}")


def error_handling_example():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    bot = WeChatBot(base_url="http://127.0.0.1:5000")
    
    # 示例1: 处理参数验证错误
    print("\n1. 参数验证错误:")
    try:
        bot.send_text("", "消息内容")
    except ValidationError as e:
        print(f"捕获到验证错误: {e}")
        print(f"错误字段: {e.field}")
    
    # 示例2: 处理API错误
    print("\n2. API错误:")
    try:
        bot.get_friend_info("invalid_wxid_that_does_not_exist")
    except APIError as e:
        print(f"捕获到API错误: {e}")
        print(f"错误代码: {e.code}")
        print(f"响应数据: {e.response}")
    
    # 示例3: 处理网络错误
    print("\n3. 网络错误:")
    try:
        bad_bot = WeChatBot(base_url="http://invalid-url-that-does-not-exist")
        bad_bot.health_check()
    except Exception as e:
        print(f"捕获到网络错误: {e}")


def advanced_example():
    """高级用法示例"""
    print("\n=== 高级用法示例 ===")
    
    # 自定义请求头
    bot = WeChatBot(
        base_url="http://127.0.0.1:5000",
        headers={"User-Agent": "MyWeChatBot/1.0"},
        timeout=60
    )
    
    # 禁用日志
    quiet_bot = WeChatBot(
        base_url="http://127.0.0.1:5000",
        enable_logging=False
    )
    
    print("\n配置完成:")
    print(f"- 自定义请求头客户端: {bot.headers}")
    print(f"- 静默客户端: {quiet_bot.enable_logging}")


if __name__ == "__main__":
    # 运行同步示例
    sync_example()

    # 运行配置示例
    config_example()
    
    # 运行错误处理示例
    error_handling_example()
    
    # 运行高级用法示例
    advanced_example()
    
    print("\n=== 所有示例运行完成 ===")
