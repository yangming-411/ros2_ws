#!/usr/bin/env python3
# 百度语音交互系统启动文件
# 功能：启动ASR(语音识别)、LLM(大语言模型)、TTS(语音合成)三个核心节点
# 注意：敏感信息(API密钥)必须通过环境变量设置，不要硬编码在代码中！

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch.event_handlers import OnProcessStart
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, EnvironmentVariable
import os

def generate_launch_description():
    # ==================== 参数声明 ====================
    # 百度ASR密钥（必须通过环境变量设置，示例值已移除）
    baidu_app_id = DeclareLaunchArgument(
        'baidu_app_id',
        default_value=os.environ.get('BAIDU_APP_ID', ''),
        description='百度语音识别APP ID（从环境变量 BAIDU_APP_ID 读取）'
    )

    baidu_api_key = DeclareLaunchArgument(
        'baidu_api_key',
        default_value=os.environ.get('BAIDU_API_KEY', ''),
        description='百度语音识别API KEY（从环境变量 BAIDU_API_KEY 读取）'
    )

    baidu_secret_key = DeclareLaunchArgument(
        'baidu_secret_key',
        default_value=os.environ.get('BAIDU_SECRET_KEY', ''),
        description='百度语音识别SECRET KEY（从环境变量 BAIDU_SECRET_KEY 读取）'
    )

    # DeepSeek LLM参数
    deepseek_api_key = DeclareLaunchArgument(
        'deepseek_api_key',
        default_value=os.environ.get('DEEPSEEK_API_KEY', ''),
        description='DeepSeek API密钥（从环境变量 DEEPSEEK_API_KEY 读取）'
    )
    deepseek_api_url = DeclareLaunchArgument(
        'deepseek_api_url',
        default_value='https://api.deepseek.com/v1/chat/completions',
        description='DeepSeek API接口地址'
    )

    # 系统控制参数
    enable_llm = DeclareLaunchArgument(
        'enable_llm',
        default_value='true',
        description='是否启用LLM节点（true/false）'
    )
    namespace = DeclareLaunchArgument(
        'namespace',
        default_value='voice_assistant',
        description='节点命名空间（用于多机器人区分）'
    )
    log_level = DeclareLaunchArgument(
        'log_level',
        default_value='info',
        description='日志级别（debug/info/warn/error/fatal）'
    )

    # ==================== 节点启动 ====================
    # 1. ASR节点：音频 → 文本
    # 订阅机器人端的音频话题 /audio/audio，发布识别结果到 /voice/text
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

    # 2. LLM节点：文本 → 回应文本（依赖ASR节点先启动）
    # 订阅 /voice/text，处理后发布回应到 /llm/response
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

    # 3. TTS节点：回应文本 → 语音
    # 订阅 /llm/response，合成语音后发布到 /audio/tts
    tts_node = Node(
        package='ai_robot',
        executable='tts_node',
        name='tts_node',
        namespace=LaunchConfiguration('namespace'),
        output='screen',
        arguments=['--ros-args', '--log-level', LaunchConfiguration('log_level')],
        parameters=[{'output_topic': '/audio/tts'}]  # 发布到机器人端的播放话题
    )

    # ==================== 节点依赖关系 ====================
    # 确保节点按顺序启动：ASR → LLM → TTS
    wait_for_asr = RegisterEventHandler(
        event_handler=OnProcessStart(
            target_action=asr_node,
            on_start=[llm_node]  # ASR启动后再启动LLM
        )
    )

    wait_for_llm = RegisterEventHandler(
        event_handler=OnProcessStart(
            target_action=llm_node,
            on_start=[tts_node]  # LLM启动后再启动TTS
        )
    )

    # ==================== 返回启动描述 ====================
    return LaunchDescription([
        # 参数声明
        baidu_app_id, baidu_api_key, baidu_secret_key,
        deepseek_api_key, deepseek_api_url,
        enable_llm, namespace, log_level,
        
        # 节点启动（按依赖顺序）
        asr_node,
        wait_for_asr,
        wait_for_llm
    ])