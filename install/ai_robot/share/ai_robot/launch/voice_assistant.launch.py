 #!/home/bao/ros2_venv/bin/python3

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import LaunchConfiguration, EnvironmentVariable
import os
from launch.substitutions import TextSubstitution  # 新增导入


def generate_launch_description():
    # 1. 百度ASR参数（不变）
    baidu_app_id = DeclareLaunchArgument(
    'baidu_app_id',
    default_value=TextSubstitution(text='119460338'),  # 显式指定为字符串
    description='百度语音识别APP ID'
    )
    
    baidu_api_key = DeclareLaunchArgument(
    'baidu_api_key',
    default_value=TextSubstitution(text='xSA7K6Ep2go1JSnrF0uVSQCv'),
    description='百度语音识别API KEY'
    )
    
    baidu_secret_key = DeclareLaunchArgument(
    'baidu_secret_key',
    default_value=TextSubstitution(text='TQg3Ia4aNHpUcaeDyfrytPC1MhMdlAEB'),
    description='百度语音识别SECRET KEY'
    )
    
    # 2. DeepSeek LLM参数（修改：支持环境变量）
    # 修改 deepseek_api_key 的声明：直接从os.environ读取
    deepseek_api_key = DeclareLaunchArgument(
        'deepseek_api_key',
        default_value=os.environ.get('DEEPSEEK_API_KEY', ''),  # 直接读系统环境变量
        description='DeepSeek API密钥（从环境变量DEEPSEEK_API_KEY读取）'
    )
    
    deepseek_api_url = DeclareLaunchArgument(
        'deepseek_api_url',
        default_value='https://api.deepseek.com/v1/chat/completions',
        description='DeepSeek API接口地址'
    )
    
    # 3. 其他通用参数（新增：日志级别）
    audio_device = DeclareLaunchArgument(
        'audio_device',
        default_value='default',
        description='音频设备名称（通过arecord -l查看）'
    )
    
    enable_llm = DeclareLaunchArgument(
        'enable_llm',
        default_value='true',
        description='是否启用LLM节点'
    )
    
    namespace = DeclareLaunchArgument(
        'namespace',
        default_value='voice_assistant',
        description='节点命名空间（多实例运行时区分）'
    )
    
    log_level = DeclareLaunchArgument(
        'log_level',
        default_value='info',
        description='日志级别（debug, info, warn, error, fatal）'
    )
    
    # 4. 音频采集节点（不变）
    audio_record = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('audio_record'),
                'launch/record.launch.py'
            )
        ),
        launch_arguments={
            'device': LaunchConfiguration('audio_device'),
            'channels': '1',
            'sample_rate': '16000'
        }.items()
    )
    
    # 5. 音频播放节点（不变）
    audio_play = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('audio_play'),
                'launch/play.launch.py'
            )
        ),
        launch_arguments={
        'input_topic': '/audio/tts',  # 核心：订阅TTS生成的语音话题
        'buffer_size': '4096',  # 增大缓冲区，减少欠载
        'volume': '0.8',  # 降低音量
        'namespace': LaunchConfiguration('namespace'),  # 继承命名空间
        'log_level': LaunchConfiguration('log_level')  # 继承日志级别
        }.items()
    )
    
    # 6. ASR节点（修改：使用统一日志级别）
    asr_node = Node(
        package='ai_robot',
        executable='baidu_asr_node',
        name='baidu_asr_node',
        namespace=LaunchConfiguration('namespace'),
        output='screen',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        parameters=[
            {'app_id': LaunchConfiguration('baidu_app_id')},
            {'api_key': LaunchConfiguration('baidu_api_key')},
            {'secret_key': LaunchConfiguration('baidu_secret_key')}
        ]
    )
    
    # 7. LLM节点（文本→响应文本：/llm/response）
    llm_node = Node(
        package='ai_robot',
        executable='llm_node',
        name='llm_node',
        namespace=LaunchConfiguration('namespace'),
        output='screen',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        condition=IfCondition(LaunchConfiguration('enable_llm')),
        parameters=[
            {'api_key': LaunchConfiguration('deepseek_api_key')},
            {'api_url': LaunchConfiguration('deepseek_api_url')}
        ]
    )
    
    # 8. TTS节点（修改：使用统一日志级别）
    tts_node = Node(
        package='ai_robot',
        executable='tts_node',
        name='tts_node',
        namespace=LaunchConfiguration('namespace'),
        output='screen',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        parameters=[{
            'output_topic': '/audio/tts'  # 核心：TTS生成的语音发布到该话题
        }]
    )
    
    return LaunchDescription([
        # 参数声明
        baidu_app_id,
        baidu_api_key,
        baidu_secret_key,
        deepseek_api_key,
        deepseek_api_url,
        audio_device,
        enable_llm,
        namespace,
        log_level,
        # 节点启动
        audio_record,  # 1. 采集音频
        asr_node,      # 2. 音频→文本
        llm_node,      # 3. 文本→响应文本
        tts_node,      # 4. 响应文本→语音
        audio_play     # 5. 播放语音（反馈给用户）
    ])