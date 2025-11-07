# baidu_asr.launch.py
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    # 1. 设置环境变量（从launch参数获取）
    return LaunchDescription([
        # 声明launch参数
        DeclareLaunchArgument(
            'baidu_app_id',
            description='百度语音识别APP_ID',
            default_value=''
        ),
        DeclareLaunchArgument(
            'baidu_api_key',
            description='百度语音识别API_KEY',
            default_value=''
        ),
        DeclareLaunchArgument(
            'baidu_secret_key',
            description='百度语音识别SECRET_KEY',
            default_value=''
        ),
        
        # 设置环境变量
        SetEnvironmentVariable(
            'BAIDU_APP_ID',
            LaunchConfiguration('baidu_app_id')
        ),
        SetEnvironmentVariable(
            'BAIDU_API_KEY',
            LaunchConfiguration('baidu_api_key')
        ),
        SetEnvironmentVariable(
            'BAIDU_SECRET_KEY',
            LaunchConfiguration('baidu_secret_key')
        ),
        
        # 启动百度ASR节点
        Node(
            package='baidu_asr',  # 请替换为实际包名
            executable='baidu_asr_node',
            name='baidu_asr',
            output='screen',
            emulate_tty=True,
            parameters=[],
            remappings=[
                ('/audio/audio', '/audio/recorded_audio'),  # 映射到实际音频话题
                ('/voice/text', '/asr_results')             # 映射到实际结果话题
            ]
        )
    ])