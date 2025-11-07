# 保存为 llm_launch.py，放在包的 launch 目录下
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, EnvironmentVariable

def generate_launch_description():
    return LaunchDescription([
        # 声明启动参数：API密钥和URL（支持从命令行或环境变量传入）
        DeclareLaunchArgument(
            'api_key',
            default_value=EnvironmentVariable('DEEPSEEK_API_KEY', default=''),
            description='DeepSeek API的密钥（必填）'
        ),
        DeclareLaunchArgument(
            'api_url',
            default_value='https://api.deepseek.com/v1/chat/completions',
            description='DeepSeek API的请求地址（默认已配置）'
        ),
        
        # 启动LLM节点
        Node(
            package='llm_service',  # 替换为你的包名
            executable='llm_node',       # 节点可执行文件名（需在setup.py中配置）
            name='llm_node',
            output='screen',
            parameters=[
                {
                    'api_key': LaunchConfiguration('api_key'),  # 传递API密钥参数
                    'api_url': LaunchConfiguration('api_url')   # 传递API地址参数
                }
            ],
            remappings=[
                # 可选：根据需要重映射话题
                # ('/voice/text', '/asr/result'),  # 若ASR输出话题不同，可在此重映射
                # ('/llm/response', '/robot/reply')  # 若需修改回复输出话题
            ],
            emulate_tty=True  # 确保日志输出正常显示颜色和换行
        )
    ])