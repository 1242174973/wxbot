# 微信机器人SDK

一个功能完整的微信机器人API Python SDK，提供同步和异步两种调用方式。

## 功能特性

- ✅ 完整的API接口封装
- ✅ 同步和异步调用支持
- ✅ 完善的参数验证
- ✅ 统一的错误处理
- ✅ 详细的日志记录
- ✅ 结构化的数据对象
- ✅ 符合PEP8规范
- ✅ 完整的代码文档

## 安装

```bash
# 克隆项目
git clone <repository-url>
cd wxbot

# 安装依赖
pip install -r requirements.txt

# 或者使用setup.py安装
pip install -e .
```

## 快速开始

### 同步调用

```python
from wxbot_sdk import WeChatBot

# 初始化客户端
bot = WeChatBot(base_url="http://127.0.0.1:5000")

# 健康检查
if bot.health_check():
    print("服务正常")

# 获取好友列表
friends = bot.get_friends()
for friend in friends:
    print(f"{friend.nickname} - {friend.wxid}")

# 发送文本消息
result = bot.send_text("wxid_xxx", "你好")
print(f"发送结果: {result.success}")
```

### 异步调用

```python
import asyncio
from wxbot_sdk import AsyncWeChatBot

async def main():
    # 使用上下文管理器
    async with AsyncWeChatBot(base_url="http://127.0.0.1:5000") as bot:
        # 并发获取数据
        status, friends, chatrooms = await asyncio.gather(
            bot.get_status(),
            bot.get_friends(),
            bot.get_chatrooms()
        )
        
        print(f"服务状态: {status.service_running}")
        print(f"好友数量: {len(friends)}")
        print(f"群聊数量: {len(chatrooms)}")

asyncio.run(main())
```

## API文档

### 用户登录信息

#### get_current_login_info()
获取当前登录信息

```python
login_info = bot.get_current_login_info()
# login_info.login_status: 登录状态
# login_info.user_info: 用户信息
# login_info.device_info: 设备信息
```

### 系统配置

#### get_config()
查询完整配置

```python
config = bot.get_config()
```

#### get_config_item(key)
查询指定配置项

```python
value = bot.get_config_item("auto_reply")
```

#### update_config(config)
更新配置

```python
success = bot.update_config({"key": "value"})
```

#### update_config_item(key, value)
更新指定配置项

```python
success = bot.update_config_item("auto_reply", True)
```

### 联系人和群组

#### get_friends()
获取好友列表

```python
friends = bot.get_friends()
for friend in friends:
    print(f"{friend.nickname} - {friend.wxid}")
```

#### get_friend_info(wxid)
查询指定好友信息

```python
friend = bot.get_friend_info("wxid_xxx")
print(friend.nickname, friend.remark)
```

#### get_chatrooms()
获取群列表

```python
rooms = bot.get_chatrooms()
for room in rooms:
    print(f"{room.room_name} ({room.member_count}人)")
```

#### get_chatroom_members(roomid)
获取群成员列表

```python
members = bot.get_chatroom_members("xxx@chatroom")
for member in members:
    print(f"{member.nickname} - 管理员: {member.is_admin}")
```

#### invite_to_chatroom(roomid, wxid_list)
邀请好友进群

```python
result = bot.invite_to_chatroom("xxx@chatroom", ["wxid1", "wxid2"])
```

#### modify_chatroom_name(roomid, new_name)
修改群名称

```python
result = bot.modify_chatroom_name("xxx@chatroom", "新群名")
```

### 小程序

#### get_mini_program_code(appid)
获取小程序code

```python
code_info = bot.get_mini_program_code("wx1234567890")
print(code_info.code, code_info.session_key)
```

### 消息

#### send_text(to_wxid, content)
发送普通文本消息

```python
result = bot.send_text("wxid_xxx", "消息内容")
```

#### send_at_text(roomid, at_wxid, content)
发送群聊@文本消息

```python
result = bot.send_at_text("xxx@chatroom", "wxid_xxx", "@你好")
```

#### send_image(to_wxid, image_data, is_base64)
发送图片消息

```python
# 使用URL
result = bot.send_image("wxid_xxx", "https://example.com/image.jpg")

# 使用Base64
result = bot.send_image("wxid_xxx", base64_string, is_base64=True)
```

#### send_file(to_wxid, file_data, is_base64, filename)
发送文件消息

```python
result = bot.send_file("wxid_xxx", "https://example.com/file.pdf")
result = bot.send_file("wxid_xxx", base64_string, is_base64=True, filename="doc.pdf")
```

#### send_card(to_wxid, card_wxid)
发送名片消息

```python
result = bot.send_card("wxid_xxx", "wxid_card")
```

#### message_to_text(msgid)
消息转文本

```python
text = bot.message_to_text("msgid_xxx")
```

### 系统状态

#### get_status()
检查微信服务状态

```python
status = bot.get_status()
print(f"服务运行: {status.service_running}")
print(f"微信连接: {status.wechat_connected}")
```

#### health_check()
健康检查

```python
if bot.health_check():
    print("服务正常")
```

## 错误处理

SDK定义了多种异常类型：

```python
from wxbot_sdk.exceptions import (
    WeChatBotError,
    APIError,
    ValidationError,
    NetworkError
)

try:
    bot.send_text("", "消息")
except ValidationError as e:
    print(f"参数验证错误: {e}")
except APIError as e:
    print(f"API错误: {e} (code: {e.code})")
except NetworkError as e:
    print(f"网络错误: {e}")
except WeChatBotError as e:
    print(f"SDK错误: {e}")
```

## 配置选项

```python
bot = WeChatBot(
    base_url="http://127.0.0.1:5000",  # API基础URL
    timeout=30,                           # 请求超时时间（秒）
    headers={"User-Agent": "MyApp/1.0"},  # 自定义请求头
    enable_logging=True                   # 是否启用日志
)
```

## 日志配置

```python
import logging
from wxbot_sdk.utils import setup_logger

# 配置日志
logger = setup_logger(
    level=logging.INFO,      # 日志级别
    log_file="wxbot.log"     # 日志文件（可选）
)
```

## 运行示例

```bash
# 运行完整示例
python example.py

# 运行单元测试
python test_sdk.py
```

## 项目结构

```
wxbot/
├── wxbot_sdk/           # SDK包
│   ├── __init__.py     # 包初始化
│   ├── client.py       # 同步客户端
│   ├── async_client.py # 异步客户端
│   ├── models.py       # 数据模型
│   ├── exceptions.py   # 异常定义
│   └── utils.py        # 工具函数
├── example.py          # 使用示例
├── test_sdk.py         # 单元测试
├── requirements.txt    # 依赖列表
├── setup.py           # 安装配置
└── README.md          # 说明文档
```

## 依赖项

- requests >= 2.31.0
- aiohttp >= 3.9.0
- typing-extensions >= 4.8.0

## 开发依赖

- pytest >= 7.0.0
- pytest-asyncio >= 0.21.0
- black >= 23.0.0
- flake8 >= 6.0.0
- mypy >= 1.0.0

## License

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

- Issues: https://github.com/yourusername/wxbot-sdk/issues
- Email: your.email@example.com
