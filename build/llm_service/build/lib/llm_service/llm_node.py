#!/home/bao/ros2_venv/bin/python3
import rclpy
from rclpy.node import Node
import requests  # 使用requests库替代openai包
from std_msgs.msg import String
import json

class LLMNode(Node):
    def __init__(self):
        super().__init__('llm_node')
        
        # 配置DeepSeek API Key和URL
        self.declare_parameter('api_key', '')
        self.declare_parameter('api_url', 'https://api.deepseek.com/v1/chat/completions')  # DeepSeek API地址
        self.api_key = self.get_parameter('api_key').value
        self.api_url = self.get_parameter('api_url').value
        
        # 系统提示词
        self.system_prompt = (
            "你是一个服务机器人。请用简短、友好的语言回复用户的问题，"
            "回答长度不超过20字。如果用户给出指令，请解析为机器人可执行的命令。"
        )
        
        # 创建发布者和订阅者
        self.response_pub = self.create_publisher(String, '/llm/response', 10)
        self.text_sub = self.create_subscription(
            String,
            '/voice/text',
            self.text_callback,
            10
        )
        
        # 对话历史管理
        self.conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        self.get_logger().info("DeepSeek节点已启动")

    def text_callback(self, msg):
        user_text = msg.data
        
        # 添加到对话历史
        self.conversation_history.append({"role": "user", "content": user_text})
        
        try:
            # 准备请求数据
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            payload = {
                "model": "deepseek-chat",  # 使用DeepSeek的聊天模型
                "messages": self.conversation_history,
                "max_tokens": 50,
                "temperature": 0.7
            }
            
            # 调用DeepSeek API
            response = requests.post(
                self.api_url,
                headers=headers,
                data=json.dumps(payload),
                timeout=30  # 设置超时时间为30秒
            )
            
            # 检查响应状态
            response.raise_for_status()  # 如果请求失败，抛出异常
            response_data = response.json()
            
            # 获取回复
            bot_text = response_data["choices"][0]["message"]["content"]
            self.get_logger().info(f"用户: {user_text}")
            self.get_logger().info(f"机器人: {bot_text}")
            
            # 添加到对话历史并保持合理长度
            self.conversation_history.append({"role": "assistant", "content": bot_text})
            if len(self.conversation_history) > 6:  # 保留最近3轮对话
                self.conversation_history = [self.conversation_history[0]] + self.conversation_history[-5:]
            
            # 发布回复
            self.response_pub.publish(String(data=bot_text))
            
        except Exception as e:
            self.get_logger().error(f"API调用失败: {str(e)}")
            # 发布错误提示
            self.response_pub.publish(String(data="抱歉，我遇到了一些问题，请稍后再试"))

def main():
    rclpy.init()
    node = LLMNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()