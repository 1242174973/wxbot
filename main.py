import json

from flask import Flask, request

# 创建Flask应用实例
app = Flask(__name__)

myWxId = 'wxid_3ppoc6598k6c22'


# 定义路由和视图函数
def callbackAtMyself(msg):
    # @千寻 信息
    reMsg = msg.split()[1]
    print(f'真实消息: {reMsg}')
    pass


@app.route('/wx/callback', methods=['GET', 'POST'])
def callback():
    # 从请求中获取 JSON 数据（已经是字典格式）
    request_data = request.json

    if not request_data:
        return 'No JSON data received', 400

    # 直接使用 request_data，不需要 json.loads()
    data = request_data.get('data')
    if data.get("from_wxid"):
        msg = data.get("msg")
        if data and data.get('at_user_list'):
            atUserList = data.get('at_user_list')
            if myWxId in atUserList:
                print('收到@自己的群聊消息: ' + msg)
                callbackAtMyself(msg)
            else:
                print('收到@他人群聊消息: ' + msg)
        else:
            print('收到群聊消息: ' + str(msg))
    else:
        print('收到其他消息: ' + str(request_data))
    return 'success!'


# 启动应用
if __name__ == '__main__':
    app.run(debug=True, port=8890)
