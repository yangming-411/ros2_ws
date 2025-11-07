#!/home/bao/ros2_venv/bin/python3
# 指定Python解释器路径（使用项目虚拟环境，确保依赖版本一致）

# 导入ROS2核心库：用于节点创建、消息处理
import rclpy
from rclpy.node import Node

# 导入音频播放库：sounddevice封装了PortAudio，支持跨平台音频输出
import sounddevice as sd  

# 导入数值计算库：用于处理音频数组（将字节流转换为可播放的音频数据）
import numpy as np       

# 导入自定义音频消息类型：与发布端（如TTS节点）的消息格式一致
from audio_msgs.msg import AudioData  


class PlayNode(Node):
    """音频播放节点：订阅文本转语音(TTS)节点发布的音频数据，通过扬声器实时播放"""
    def __init__(self):
        # 初始化父类Node，节点名称为'play_node'（需在ROS2系统中唯一）
        super().__init__('play_node')  

        # 1. 声明参数（与launch文件参数对应，支持动态配置）
        # 订阅的音频话题：默认'/audio/tts'（需与TTS节点的输出话题一致）
        self.declare_parameter('input_topic', '/audio/tts')      
        # 音频播放设备：默认'hw:0,0'（通过aplay -l查询系统可用设备）
        self.declare_parameter('device', 'hw:0,0')              
        # 缓冲区大小：默认4096（平衡延迟与流畅度，值过小可能卡顿）
        self.declare_parameter('buffer_size', 4096)              
        # 采样率：默认16000Hz（必须与TTS输出的音频采样率一致，否则声音失真）
        self.declare_parameter('sample_rate', 16000)             
        # 声道数：默认1（单声道，语音场景无需立体声，减少数据量）
        self.declare_parameter('channels', 1)                    
        # 音量：默认1.0（范围0.0-1.0，可通过参数调低避免爆音）
        self.declare_parameter('volume', 1.0)                    

        # 2. 读取参数值（从ROS2参数服务器获取实际配置，支持命令行覆盖）
        self.input_topic = self.get_parameter('input_topic').value
        self.device = self.get_parameter('device').value
        self.buffer_size = self.get_parameter('buffer_size').value
        self.sample_rate = self.get_parameter('sample_rate').value
        self.channels = self.get_parameter('channels').value
        self.volume = self.get_parameter('volume').value

        # 3. 初始化音频输出流（核心：配置与TTS输出匹配的格式，否则播放异常）
        try:
            self.stream = sd.OutputStream(
                device=self.device,           # 播放设备（需与系统识别的设备名一致）
                samplerate=self.sample_rate,  # 采样率（必须与TTS生成的音频一致，否则速度异常）
                channels=self.channels,       # 声道数（单声道，与语音场景匹配）
                blocksize=self.buffer_size,   # 缓冲区大小（影响延迟，需根据硬件调整）
                dtype='int16'                 # 数据类型（16位整数，多数TTS默认输出格式）
            )
            self.stream.start()  # 启动音频流（开始监听输出缓冲区）
            self.get_logger().info(f"✅ 音频流已启动（设备: {self.device}）")
        except Exception as e:
            # 设备初始化失败的常见原因：设备名错误/被占用/权限不足
            self.get_logger().fatal(f"❌ 初始化音频设备失败：{str(e)}")
            self.get_logger().fatal("请检查：1) 设备名称是否正确（通过aplay -l查看） 2) 设备是否被其他程序占用")
            return  # 初始化失败则退出，避免后续错误

        # 4. 订阅TTS节点发布的音频话题（关键：话题名称必须与TTS输出一致，否则收不到消息）
        self.audio_sub = self.create_subscription(
            AudioData,               # 订阅的消息类型（与发布端一致）
            self.input_topic,        # 订阅的话题名（从参数获取，支持动态配置）
            self.audio_callback,     # 接收到消息后的处理函数
            100                      # 消息队列大小（增大避免高频率消息丢失）
        )

        # 打印启动成功信息（展示关键配置，方便调试时确认参数是否生效）
        self.get_logger().info(
            f"✅ 音频播放节点启动成功\n"
            f"  - 订阅话题: {self.input_topic}\n"
            f"  - 设备: {self.device}\n"
            f"  - 格式: {self.sample_rate}Hz, {self.channels}声道, 16位\n"
            f"  - 缓冲区: {self.buffer_size}\n"
            f"  - 音量: {self.volume}"
        )

    def audio_callback(self, msg: AudioData):
        """
        音频消息处理回调函数：将接收到的AudioData消息转换为可播放的音频数据并输出
        
        参数:
            msg: AudioData消息，包含采样率、声道数、字节流数据等信息
        """
        try:
            # 步骤1：将ROS消息中的字节列表转换为numpy数组（需与音频格式匹配）
            # 消息中的data是uint8列表，先转为bytes，再解析为int16类型的音频数组
            audio_data = np.frombuffer(bytes(msg.data), dtype=np.int16)
            
            # 步骤2：应用音量调整（如果音量不是1.0，按比例缩放音频数据）
            if self.volume != 1.0:
                # 缩放后需转回int16类型（避免数据溢出导致爆音）
                audio_data = (audio_data * self.volume).astype(np.int16)
            
            # 步骤3：将音频数据写入输出流（非阻塞操作，由音频驱动处理播放）
            self.stream.write(audio_data)
            
            # 调试信息：仅在log_level=debug时显示（方便优化缓冲区大小）
            # 用 stream.blocksize 替代 buffer_size（blocksize 是 OutputStream 实际支持的属性）
            self.get_logger().debug(f"播放音频: {len(audio_data)}样本, 缓冲区大小: {self.stream.blocksize}")
            
        except Exception as e:
            self.get_logger().error(f"❌ 播放音频失败：{str(e)}")

    def destroy_node(self):
        """节点销毁时释放资源（避免音频设备被占用，影响下次启动）"""
        if hasattr(self, 'stream') and self.stream:
            self.stream.stop()   # 停止音频流（停止播放）
            self.stream.close()  # 关闭音频流（释放设备句柄）
            self.get_logger().info("音频流已关闭")
        super().destroy_node()  # 调用父类销毁方法，释放ROS2资源


def main(args=None):
    """节点主函数：初始化ROS2环境，启动节点并保持运行"""
    rclpy.init(args=args)  # 初始化ROS2上下文（必须在创建节点前调用）
    node = PlayNode()      # 创建PlayNode实例（触发__init__初始化）
    try:
        rclpy.spin(node)   # 阻塞等待，保持节点运行（处理订阅消息和回调）
    except KeyboardInterrupt:
        # 捕获用户Ctrl+C中断，友好提示退出
        node.get_logger().info("用户中断，退出节点")
    finally:
        node.destroy_node()  # 销毁节点，释放音频设备等资源
        rclpy.shutdown()     # 关闭ROS2上下文（清理所有资源）


if __name__ == '__main__':
    main()  # 程序入口：执行主函数