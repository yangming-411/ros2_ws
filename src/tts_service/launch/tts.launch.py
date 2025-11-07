
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument  # 用于声明可配置参数
from launch.substitutions import LaunchConfiguration, EnvironmentVariable  # 用于参数替换和环境变量获取


def generate_launch_description():
    """生成启动描述，定义节点启动参数和配置"""
    
    # 1. 声明可配置的启动参数（允许用户启动时通过命令行修改）
    # 发音人参数：0-普通女声，1-普通男声，3-情感女声，4-情感男声
    declare_voice_arg = DeclareLaunchArgument(
        name='voice',  # 参数名称
        default_value='0',  # 默认值
        description='百度TTS发音人选择（0-普通女声，1-普通男声，3-情感女声，4-情感男声）'
    )
    
    # 语速参数：0-9（5为默认）
    declare_speed_arg = DeclareLaunchArgument(
        name='speed',
        default_value='5',
        description='语速控制（0-9，数值越大语速越快）'
    )
    
    # 音调参数：0-9（5为默认）
    declare_pitch_arg = DeclareLaunchArgument(
        name='pitch',
        default_value='5',
        description='音调控制（0-9，数值越大音调越高）'
    )
    
    # 音量参数：0-9（5为默认）
    declare_volume_arg = DeclareLaunchArgument(
        name='volume',
        default_value='5',
        description='音量控制（0-9，数值越大音量越大）'
    )
    
    # 输入/输出话题参数（默认与节点代码中一致，可通过命令行修改）
    declare_input_topic_arg = DeclareLaunchArgument(
        name='input_topic',
        default_value='/llm/response',
        description='TTS节点订阅的文本输入话题'
    )
    declare_output_topic_arg = DeclareLaunchArgument(
        name='output_topic',
        default_value='/audio/tts',
        description='TTS节点发布的音频输出话题'
    )


    # 2. 定义TTS节点配置
    tts_node = Node(
        package='baidu_tts',  # 节点所属的包名（需与setup.py中的package_name一致）
        executable='baidu_tts_node',  # 节点可执行文件名（需与setup.py中entry_points定义一致）
        name='baidu_tts_node',  # 节点启动后的名称（可自定义，用于区分同名节点）
        output='screen',  # 节点输出日志到控制台（方便调试）
        parameters=[
            # 传递参数给节点（与节点中declare_parameters定义的参数对应）
            {
                'input_topic': LaunchConfiguration('input_topic'),  # 输入话题（引用上面声明的参数）
                'output_topic': LaunchConfiguration('output_topic'),  # 输出话题（引用上面声明的参数）
                'voice': LaunchConfiguration('voice'),  # 发音人（引用上面声明的参数）
                'speed': LaunchConfiguration('speed'),  # 语速（引用上面声明的参数）
                'pitch': LaunchConfiguration('pitch'),  # 音调（引用上面声明的参数）
                'volume': LaunchConfiguration('volume')  # 音量（引用上面声明的参数）
            }
        ],
        # 传递环境变量给节点（节点中通过os.environ获取）
        env=[
            # 百度API密钥从系统环境变量获取（避免硬编码敏感信息）
            ('BAIDU_API_KEY', EnvironmentVariable('BAIDU_API_KEY')),
            ('BAIDU_SECRET_KEY', EnvironmentVariable('BAIDU_SECRET_KEY'))
        ]
    )


    # 3. 组装启动描述：将所有声明的参数和节点加入启动流程
    return LaunchDescription([
        # 先声明参数
        declare_voice_arg,
        declare_speed_arg,
        declare_pitch_arg,
        declare_volume_arg,
        declare_input_topic_arg,
        declare_output_topic_arg,
        # 再启动节点
        tts_node
    ])