#!/home/bao/ros2_venv/bin/python3
# 指定Python解释器路径，确保使用正确的虚拟环境

# 导入ROS2核心库
import rclpy
from rclpy.node import Node
# 导入音频采集库（基于PortAudio的跨平台音频处理库）
import sounddevice as sd
# 导入数值计算库（用于音频数据处理）
import numpy as np
# 导入自定义音频消息类型（用于ROS2话题通信）
from audio_msgs.msg import AudioData  


class RecordNode(Node):
    """
    音频采集节点：通过麦克风采集音频数据，转换为ROS2消息并发布
    
    核心功能：
    - 初始化音频输入设备（麦克风）
    - 实时采集音频数据（16位PCM格式）
    - 将音频数据封装为AudioData消息并发布到指定话题
    - 节点销毁时释放音频设备资源
    """
    
    def __init__(self):
        # 初始化父类Node，节点名称为'record_node'（需保证唯一性）
        super().__init__('record_node')
        
        # ==================== 参数声明 ====================
        # 声明ROS2参数（可通过launch文件或命令行动态配置）
        # 设备名称：默认'hw:0,1'（硬件设备标识，格式为"hw:<card>,<device>"）
        self.declare_parameter('device', 'hw:0,1')
        # 采样率：默认16000Hz（语音处理标准采样率，兼顾质量与性能）
        self.declare_parameter('sample_rate', 16000)
        # 声道数：默认1（单声道，语音场景无需立体声，减少数据量）
        self.declare_parameter('channels', 1)
        
        # 读取参数值（从声明的参数中获取实际配置值）
        self.device = self.get_parameter('device').value
        self.sample_rate = self.get_parameter('sample_rate').value
        self.channels = self.get_parameter('channels').value
        self.bit_depth = 16  # 固定16位PCM（语音处理常用格式，平衡精度与数据量）
        
        # 计算每帧音频数据大小（30ms/帧，与语音活动检测（VAD）的时间窗口匹配，减少延迟）
        # 16000Hz采样率下，30ms对应 16000 * 0.03 = 480 个采样点
        self.blocksize = int(self.sample_rate * 0.03)
        
        # 创建ROS2发布者：发布音频数据到话题'/audio/audio'，队列长度10（防止消息堆积）
        self.audio_pub = self.create_publisher(AudioData, '/audio/audio', 10)
        
        # 初始化音频流（麦克风输入）
        self.stream = None  # 音频流对象，后续初始化
        self.init_audio_stream()  # 调用初始化方法
        
        # 打印启动信息，方便调试时确认配置
        self.get_logger().info(
            f"音频采集节点启动: 设备={self.device}, 采样率={self.sample_rate}Hz, "
            f"声道数={self.channels}, 帧大小={self.blocksize}样本"
        )
    
    def init_audio_stream(self):
        """
        初始化麦克风音频输入流
        
        使用sounddevice库创建输入流，配置采样率、声道数等参数，
        并绑定回调函数处理采集到的音频数据。
        """
        try:
            # 创建音频输入流
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,  # 采样率（与参数一致）
                channels=self.channels,      # 声道数（与参数一致）
                dtype=np.int16,              # 数据类型：16位整数（对应16位PCM格式）
                blocksize=self.blocksize,    # 每帧采样点数（30ms窗口）
                device=self.device,          # 音频设备（从参数获取）
                callback=self.audio_callback # 数据处理回调函数
            )
            self.stream.start()  # 启动流（开始采集音频）
            
        except Exception as e:
            # 初始化失败时记录错误并退出（设备不存在/权限不足等均会触发）
            self.get_logger().error(f"初始化音频设备失败: {e}")
            raise SystemExit(1)  # 非0退出码表示异常终止
    
    def audio_callback(self, indata, frames, time, status):
        """
        音频采集回调函数（由sounddevice库自动调用）
        
        每当采集到一帧音频数据（blocksize个采样点），该函数被触发，
        负责将原始音频数据转换为ROS2消息并发布。
        
        参数说明：
        - indata: 采集到的音频数据（numpy数组，shape为[blocksize, channels]）
        - frames: 实际采样点数（通常等于blocksize）
        - time: 时间戳信息（可用于同步）
        - status: 采集状态（如溢出/欠载警告）
        """
        # 若采集过程有警告（如数据溢出），记录警告信息
        if status:
            self.get_logger().warn(f"音频采集警告: {status}")
        
        # 将numpy数组（int16类型）转换为字节流（方便在ROS消息中传输）
        audio_bytes = indata.tobytes()
        
        # 构建AudioData消息（自定义消息类型）
        msg = AudioData()
        msg.sample_rate = self.sample_rate  # 填充采样率
        msg.channels = self.channels        # 填充声道数
        msg.bit_depth = self.bit_depth      # 填充位深（16位）
        # 将字节流转换为uint8列表（ROS消息中uint8[]类型需用list存储）
        msg.data = list(audio_bytes)
        
        # 发布消息到话题
        self.audio_pub.publish(msg)
    
    def destroy_node(self):
        """
        节点销毁时的资源释放
        
        重写父类方法，确保音频流在节点退出前正确关闭，避免设备占用。
        """
        if self.stream:
            self.stream.stop()   # 停止采集
            self.stream.close()  # 关闭流（释放设备资源）
        super().destroy_node()  # 调用父类销毁方法


def main(args=None):
    """节点主函数：初始化ROS2环境，启动节点并保持运行"""
    rclpy.init(args=args)  # 初始化ROS2上下文
    node = RecordNode()    # 创建节点实例（会自动执行__init__初始化）
    
    try:
        rclpy.spin(node)  # 阻塞等待，保持节点运行（处理回调和消息）
    except KeyboardInterrupt:
        # 捕获Ctrl+C中断，友好提示用户
        node.get_logger().info("用户中断（Ctrl+C），退出节点")
    finally:
        # 无论正常退出还是异常，确保节点销毁和ROS2关闭
        node.destroy_node()
        rclpy.shutdown()