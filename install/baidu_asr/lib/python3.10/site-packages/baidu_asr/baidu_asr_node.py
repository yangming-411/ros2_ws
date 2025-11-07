#!/home/bao/ros2_venv/bin/python3
import rclpy
from rclpy.node import Node
import os
import time
import numpy as np
from audio_msgs.msg import AudioData
from aip import AipSpeech
from std_msgs.msg import String

class BaiduASRNode(Node):
    def __init__(self):
        super().__init__('baidu_asr_node')
        
        # 1. 从环境变量读取百度API参数
        self.app_id = os.environ.get('BAIDU_APP_ID', '').strip()
        self.api_key = os.environ.get('BAIDU_API_KEY', '').strip()
        self.secret_key = os.environ.get('BAIDU_SECRET_KEY', '').strip()
        
        # 验证参数完整性
        self._validate_parameters()
        
        # 2. 初始化百度ASR客户端
        self.client = AipSpeech(self.app_id, self.api_key, self.secret_key)
        
        # 3. 音频缓冲区配置
        self.audio_buffer = b''  # 字节流缓冲区
        self.silence_frames = 0  # 静音帧计数
        self.max_silence_frames = 15  # 最大静音帧数（1.5秒）
        self.min_audio_length = 16000 * 0.8  # 最小音频长度（0.8秒）
        self.max_buffer_duration = 10.0  # 最大缓冲区时长（秒）
        
        # 4. 订阅RecordNode发布的音频话题
        self.audio_sub = self.create_subscription(
            AudioData,
            '/audio/audio',  # 确保与录音节点发布的话题一致
            self.audio_callback,
            10
        )
        
        # 5. 发布识别结果
        self.result_pub = self.create_publisher(
            String,
            '/voice/text',
            10
        )
        
        # 6. 添加重试机制
        self.retry_count = 0
        self.max_retries = 3
        
        self.get_logger().info(f"✅ 百度ASR节点启动成功（app_id: {self.app_id[:4]}...）")

    def _validate_parameters(self):
        """验证百度API参数是否完整"""
        if not self.app_id:
            self.get_logger().fatal("❌ 未设置环境变量 BAIDU_APP_ID")
            raise SystemExit(1)
        if not self.api_key:
            self.get_logger().fatal("❌ 未设置环境变量 BAIDU_API_KEY")
            raise SystemExit(1)
        if not self.secret_key:
            self.get_logger().fatal("❌ 未设置环境变量 BAIDU_SECRET_KEY")
            raise SystemExit(1)

    def audio_callback(self, msg):
        """处理RecordNode发布的音频数据，累积后调用百度ASR"""
        # 1. 检查音频参数是否符合百度ASR要求
        self._check_audio_params(msg)
        
        # 2. 将AudioData消息转换为字节流
        audio_bytes = bytes(msg.data)
        
        # 3. 判断是否为静音帧
        is_silence = self._is_silence(audio_bytes, msg.bit_depth)
        
        # 4. 累积音频数据或触发识别
        if not is_silence:
            self.audio_buffer += audio_bytes
            self.silence_frames = 0
        else:
            self.silence_frames += 1
            if self.silence_frames >= self.max_silence_frames and len(self.audio_buffer) > 0:
                self._process_audio()
                self.audio_buffer = b''
                self.silence_frames = 0
        
        # 5. 防止缓冲区过长（超过最大时长）
        buffer_duration = len(self.audio_buffer) / (16000 * 2)  # 16位单声道
        if buffer_duration > self.max_buffer_duration:
            self.get_logger().warn(f"⚠️ 缓冲区过长（{buffer_duration:.1f}s），强制处理")
            self._process_audio()
            self.audio_buffer = b''
            self.silence_frames = 0

    def _check_audio_params(self, msg):
        """检查音频参数是否匹配百度ASR要求"""
        if msg.sample_rate != 16000:
            self.get_logger().warn(f"⚠️ 采样率不匹配（要求16000Hz，实际{msg.sample_rate}Hz）")
        if msg.channels != 1:
            self.get_logger().warn(f"⚠️ 声道数不匹配（要求单声道，实际{msg.channels}声道）")
        if msg.bit_depth != 16:
            self.get_logger().warn(f"⚠️ 位深度不匹配（要求16位，实际{msg.bit_depth}位）")

    def _is_silence(self, audio_bytes, bit_depth):
        """判断是否为静音帧（基于音频能量）"""
        if not audio_bytes or len(audio_bytes) < 2:
            return True
        
        # 转换为int16数组计算能量
        try:
            dtype = np.int16 if bit_depth == 16 else np.int8
            samples = np.frombuffer(audio_bytes, dtype=dtype)
            energy = np.sum(np.square(samples)) / len(samples)
            return energy < 500  # 调整阈值以适应环境
        except:
            return False

    def _process_audio(self):
        """调用百度ASR API处理累积的音频数据"""
        # 过滤过短音频
        audio_duration = len(self.audio_buffer) / (2 * 16000)  # 16位单声道
        if audio_duration < self.min_audio_length / 16000:
            self.get_logger().debug(f"跳过短音频（长度：{audio_duration:.2f}秒）")
            return

        try:
            self.get_logger().info(f"🔊 发送语音识别请求（长度：{audio_duration:.2f}秒）")
            
            # 修复：使用正确的API调用格式（参数字典）
            result = self.client.asr(
                self.audio_buffer,  # 音频字节流
                'pcm',              # 格式
                16000,              # 采样率
                {                   # 参数字典（修复点）
                    'dev_pid': 1537,  # 中文普通话（带标点）
                    'channel': 1      # 单声道
                }
            )

            # 解析API返回结果
            if 'err_no' in result and result['err_no'] == 0:
                asr_text = result['result'][0]
                self.get_logger().info(f"🎤 识别结果：{asr_text}")
                # 发布识别结果到话题
                self.result_pub.publish(String(data=asr_text))
                self.retry_count = 0  # 重置重试计数器
            else:
                error_msg = result.get('err_msg', '未知错误')
                self.get_logger().error(f"识别失败（错误码{result.get('err_no', '未知')}）：{error_msg}")
                self._handle_retry()  # 处理重试逻辑

        except Exception as e:
            self.get_logger().error(f"API调用异常：{str(e)}")
            self._handle_retry()

    def _handle_retry(self):
        """处理API调用失败的重试逻辑"""
        self.retry_count += 1
        if self.retry_count <= self.max_retries:
            self.get_logger().info(f"🔄 尝试重试 ({self.retry_count}/{self.max_retries})")
            time.sleep(0.5)  # 短暂延迟后重试
            self._process_audio()
        else:
            self.get_logger().error(f"❌ 超过最大重试次数 ({self.max_retries})")
            self.retry_count = 0

def main(args=None):
    rclpy.init(args=args)
    try:
        node = BaiduASRNode()
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("用户中断，退出节点")
    except Exception as e:
        node.get_logger().fatal(f"节点崩溃: {str(e)}")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()