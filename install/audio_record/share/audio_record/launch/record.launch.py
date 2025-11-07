# 导入ROS2 launch核心模块
from launch import LaunchDescription  # 用于构建启动描述对象
from launch_ros.actions import Node   # 用于定义ROS2节点的启动配置
from launch.substitutions import LaunchConfiguration  # 用于处理参数配置（支持外部传入）


def generate_launch_description():
    """
    生成音频采集节点的启动配置描述
    
    功能：启动audio_record包中的record_node节点，并配置其核心参数（设备、采样率、声道数）
    特点：支持通过外部参数（如命令行、上层launch文件）覆盖默认参数，提高灵活性
    """
    return LaunchDescription([
        # 定义要启动的ROS2节点
        Node(
            package='audio_record',  # 节点所属的功能包名称（必须与CMakeLists.txt中定义的包名一致）
            executable='record_node',  # 节点的可执行文件名（编译后生成的二进制文件名称）
            name='record_node',  # 节点运行时的名称（可通过此名称在ROS2系统中识别节点，需唯一）
            parameters=[  # 节点的参数配置列表（键值对形式，会被传递到节点的参数服务器）
                # 音频设备参数：默认值为'hw:0,1'（硬件设备标识，格式"hw:<card>,<device>"）
                # 支持通过外部参数'device'覆盖（如命令行传入 device:=plughw:1,0）
                {'device': LaunchConfiguration('device', default='hw:0,1')},
                # 采样率参数：默认16000Hz（语音处理标准采样率，兼顾精度与数据量）
                # 支持外部参数'sample_rate'覆盖（如需要更高精度可改为44100等）
                {'sample_rate': LaunchConfiguration('sample_rate', default=16000)},
                # 声道数参数：默认1（单声道，语音场景无需立体声，减少数据传输量）
                # 支持外部参数'channels'覆盖（如需立体声可改为2）
                {'channels': LaunchConfiguration('channels', default=1)},
            ]
        )
    ])