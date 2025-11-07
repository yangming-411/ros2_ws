#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from audio_msgs.msg import AudioData
import requests
import json
import base64
import time
import threading
import os
import urllib.parse  # 新增：用于URL编码

class BaiduTTSNode(Node):
    def __init__(self):
        super().__init__('baidu_tts_node')
        
        # ROS2 参数配置（通过 launch 文件或命令行传入）
        self.declare_parameters(
            namespace='',
            parameters=[
                ('input_topic', '/llm/response'),
                ('output_topic', '/audio/tts'),
                ('voice', '0'),
                ('speed', '5'),
                ('pitch', '5'),
                ('volume', '5')
            ]
        )
        
        # 获取参数（从环境变量读取API密钥，而非ROS参数）
        self.api_key = os.environ.get('BAIDU_API_KEY', '')  # 从环境变量获取
        self.secret_key = os.environ.get('BAIDU_SECRET_KEY', '')  # 从环境变量获取
        self.input_topic = self.get_parameter('input_topic').value
        self.output_topic = self.get_parameter('output_topic').value
        self.voice = self.get_parameter('voice').value
        self.speed = self.get_parameter('speed').value
        self.pitch = self.get_parameter('pitch').value
        self.volume = self.get_parameter('volume').value
        
        # 打印API密钥信息（用于调试，生产环境可注释掉）
        self.get_logger().info(f"百度API配置: APP_ID=***{self.api_key[-4:]}, SECRET_KEY=***{self.secret_key[-4:]}")
        
        # 百度 TTS 认证
        self.token = self.get_access_token()
        self.token_refresh_timer = self.create_timer(3500, self.refresh_token)  # 每小时刷新 token
        
        # 创建 ROS2 接口
        self.subscription = self.create_subscription(
            String,
            self.input_topic,
            self.tts_callback,
            10
        )
        self.audio_pub = self.create_publisher(AudioData, self.output_topic, 10)
        
        # 音频处理线程池
        self.thread_pool = []
        self.get_logger().info("百度TTS节点已启动，等待输入文本...")

    def get_access_token(self):
        """获取百度API访问令牌"""
        url = f"https://openapi.baidu.com/oauth/2.0/token?grant_type=client_credentials&client_id={self.api_key}&client_secret={self.secret_key}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json().get('access_token')
        except Exception as e:
            self.get_logger().error(f"获取访问令牌失败: {str(e)}")
            return None

    def refresh_token(self):
        """定期刷新访问令牌"""
        self.token = self.get_access_token()
        if self.token:
            self.get_logger().info("百度TTS访问令牌已刷新")

    def tts_callback(self, msg):
        """处理TTS请求的回调函数"""
        # 在独立线程中处理TTS请求，避免阻塞主线程
        thread = threading.Thread(target=self.process_tts, args=(msg.data,))
        thread.start()
        self.thread_pool.append(thread)
        # 清理已完成线程
        self.thread_pool = [t for t in self.thread_pool if t.is_alive()]

    def process_tts(self, text):
        """处理TTS合成请求"""
        if not self.token:
            self.get_logger().error("无效的访问令牌，无法处理TTS请求")
            return

        # 对文本进行URL编码（修复特殊字符问题）
        encoded_text = urllib.parse.quote(text[:1024])  # 关键：处理特殊字符

        # 构建百度TTS请求
        url = "https://tsn.baidu.com/text2audio"
        headers = {'Content-Type': 'application/x-www-form-urlencoded'}
        payload = {
            'tex': encoded_text,  # 使用编码后的文本
            'tok': self.token,
            'cuid': 'ros2-node',
            'ctp': '1',  # 客户端类型：web=1
            'lan': 'zh',  # 中文
            'per': self.voice,  # 发音人选择
            'spd': self.speed,  # 语速
            'pit': self.pitch,   # 音调
            'vol': self.volume,  # 音量
            'aue': '6'           # 音频格式：6-mp3
        }

        try:
            self.get_logger().debug(f"TTS请求参数: {payload}")  # 调试：打印请求参数
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            response.raise_for_status()  # 检查HTTP状态码（如401/403会抛出异常）
            
            # 检查响应是否为音频
            if response.headers.get('Content-Type') == 'audio/wav':
                audio_msg = AudioData()
                audio_msg.data = response.content
                self.audio_pub.publish(audio_msg)
                self.get_logger().info(f"已合成: '{text[:20]}...' (长度: {len(audio_msg.data)}字节)")
            else:
                # 尝试解析JSON错误信息（添加异常捕获）
                try:
                    error_info = response.json()
                    self.get_logger().error(f"TTS错误: {error_info.get('err_msg', '未知错误')} (错误码: {error_info.get('err_no')})")
                except ValueError:
                    # 非JSON响应（如HTML/纯文本），输出原始内容（前200字符）
                    self.get_logger().error(f"TTS返回非JSON响应: {response.text[:200]}...")
                    self.get_logger().error(f"响应头: {response.headers}")  # 调试：打印响应头
                
        except requests.exceptions.HTTPError as e:
            # 处理HTTP错误（如401/403），输出响应内容
            self.get_logger().error(f"HTTP请求错误: {str(e)}")
            self.get_logger().error(f"响应内容: {response.text[:200]}...")  # 关键：打印错误详情
            self.get_logger().error(f"响应头: {response.headers}")  # 调试：打印响应头
        except Exception as e:
            self.get_logger().error(f"TTS请求失败: {str(e)}")

def main(args=None):
    rclpy.init(args=args)
    node = BaiduTTSNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()    