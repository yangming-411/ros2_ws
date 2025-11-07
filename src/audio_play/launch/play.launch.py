#!/home/bao/ros2_venv/bin/python3
# 指定Python解释器路径（使用项目虚拟环境，确保依赖兼容性）

# 导入ROS2 launch核心组件
from launch import LaunchDescription  # 用于构建启动描述对象
from launch_ros.actions import Node   # 用于定义ROS2节点的启动配置
from launch.actions import DeclareLaunchArgument  # 用于声明可配置的启动参数
from launch.substitutions import LaunchConfiguration  # 用于引用声明的参数值


def generate_launch_description():
    """
    生成音频播放节点的启动配置描述
    
    功能：标准化启动audio_play包中的play_node节点，通过参数配置确保与TTS输出格式匹配，
    支持动态调整播放设备、订阅话题等关键参数，方便适配不同硬件环境。
    """
    return LaunchDescription([
        # ==================== 参数声明 ====================
        # 1. 订阅的音频话题参数：需与TTS节点发布的话题一致，否则无法接收音频数据
        DeclareLaunchArgument(
            'input_topic',  # 参数名（启动时通过此名称传递自定义值）
            default_value='/audio/tts',  # 默认话题（与常见TTS节点输出话题对齐）
            description='订阅的音频话题（需与TTS输出话题一致，如百度TTS默认输出到此话题）'
        ),
        
        # 2. 音频播放设备参数：指定扬声器/耳机设备，需与系统识别的设备名匹配
        DeclareLaunchArgument(
            'device',
            default_value='hw:0,0',  # 默认设备（可通过aplay -l查询系统实际设备）
            description='音频播放设备名称（通过aplay -l查看可用设备，格式如hw:<card>,<device>）'
        ),
        
        # 3. 日志级别参数：控制节点输出的日志详细程度，方便调试
        DeclareLaunchArgument(
            'log_level',
            default_value='info',  # 默认日志级别（正常运行时输出关键信息）
            description='日志级别（debug：详细调试信息 / info：普通信息 / warn：警告信息）'
        ),

        # ==================== 节点启动配置 ====================
        Node(
            package='audio_play',  # 节点所属功能包（必须与CMakeLists.txt中定义的包名一致）
            executable='play_node',  # 节点可执行文件名（编译后生成的二进制文件）
            name='play_node',  # 节点运行时的名称（ROS2系统中唯一标识，方便查看日志）
            output='screen',  # 日志输出方式：screen表示直接打印到终端（方便实时查看）
            
            # 节点参数配置（与play_node代码中declare_parameter的参数对应）
            parameters=[
                {'input_topic': LaunchConfiguration('input_topic')},  # 订阅的话题（关联声明的参数）
                {'device': LaunchConfiguration('device')},            # 播放设备（关联声明的参数）
                
                # 以下参数固定（与TTS输出格式强相关，修改可能导致播放异常）
                {'sample_rate': 16000},  # 采样率：16000Hz（多数TTS默认输出格式，确保播放速度正常）
                {'channels': 1},         # 声道数：单声道（语音场景无需立体声，减少数据量）
                {'buffer_size': 4096},   # 缓冲区大小：平衡延迟与流畅度（硬件性能差可增大）
                {'volume': 1.0}          # 音量：默认1.0（可通过启动参数调低，如volume:=0.8）
            ],
            
            # 日志级别配置（通过命令行参数传递，覆盖节点默认日志级别）
            arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')]
        )
    ])