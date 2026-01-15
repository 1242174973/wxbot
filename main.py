from flask import Flask, request

# 创建Flask应用实例
app = Flask(__name__)


# 定义路由和视图函数
@app.route('/wx/callback',methods=['GET','POST'])
def callback():
    # 从请求中获取 JSON 数据
    request_data = request.json
    print(request_data)
    return 'Hello, World!'


# 启动应用
if __name__ == '__main__':
    app.run(debug=True, port=8890)
