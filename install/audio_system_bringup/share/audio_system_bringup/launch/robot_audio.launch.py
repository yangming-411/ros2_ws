#!/home/bao/ros2_venv/bin/python3
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration
import os

def generate_launch_description():
    # ==================== 参数声明 ====================
    # 音频设备（机器人端专属参数）
    audio_device = DeclareLaunchArgument(
        'audio_device',
        default_value='default',
        description='音频设备名称（通过 `arecord -l` 查看）'
    )
    
    # 共享参数（与PC端对齐）
    namespace = DeclareLaunchArgument(
        'namespace',
        default_value='voice_assistant',
        description='节点命名空间（多实例隔离）'
    )
    log_level = DeclareLaunchArgument(
        'log_level',
        default_value='info',
        description='日志级别（debug/info/warn/error/fatal）'
    )

    # ==================== 节点启动 ====================
    # 1. 音频采集（从麦克风获取原始音频）
    audio_record = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('audio_record'),
                'launch/record.launch.py'
            )
        ),
        launch_arguments={
            'device': LaunchConfiguration('audio_device'),  # 设备名
            'channels': '1',                                # 单声道（语音优化）
            'sample_rate': '16000',                         # 16kHz采样率（语音标准）
            'namespace': LaunchConfiguration('namespace'),  # 继承命名空间
            'log_level': LaunchConfiguration('log_level')   # 继承日志级别
        }.items()
    )

    # 2. 音频播放（输出TTS生成的语音）
    audio_play = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('audio_play'),
                'launch/play.launch.py'
            )
        ),
        launch_arguments={
            'input_topic': '/audio/tts',  # 订阅TTS生成的语音话题
            'buffer_size': '4096',        # 增大缓冲区防卡顿
            'volume': '0.8',              # 降低音量（用户体验优化）
            'namespace': LaunchConfiguration('namespace'),
            'log_level': LaunchConfiguration('log_level')
        }.items()
    )

    return LaunchDescription([
        audio_device, namespace, log_level,  # 参数声明
        audio_record, audio_play             # 节点启动
    ])