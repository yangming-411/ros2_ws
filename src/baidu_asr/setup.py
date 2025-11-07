# 导入setuptools工具包，用于定义Python包的安装方式
from setuptools import find_packages, setup
import os  # 用于处理文件路径和目录
from glob import glob  # 用于文件路径模式匹配

package_name = 'baidu_asr'  # 定义ROS2包的名称，必须与package.xml中的名称一致

setup(
    # 包的基本信息
    name=package_name,
    version='0.0.1',  # 包版本号，遵循语义化版本规则
    
    # 自动发现并包含包内所有Python模块（排除test目录）
    packages=find_packages(exclude=['test']),
    
    # 定义需要安装的数据文件，如配置文件、launch文件等
    data_files=[
        # 将包注册到ROS2的资源索引系统中
        ('share/ament_index/resource_index/packages', 
         ['resource/' + package_name]),
        
        # 安装package.xml文件，包含包的元数据
        ('share/' + package_name, ['package.xml']),
        
        # 安装launch目录下的所有launch文件（使用glob模式匹配）
        # 这些文件用于启动ROS2节点组合
        (os.path.join('share', package_name, 'launch'), 
         glob('launch/*.launch.py')),
    ],
    
    # 定义运行此包所需的依赖项
    install_requires=[
        'setuptools',          # Python包管理工具
        'rclpy',               # ROS2 Python客户端库
        'audio_msgs',          # 音频消息定义包
        'std_msgs',            # 标准消息类型包
        'numpy',               # 数值计算库
        'baidu-aip',           # 百度AI开放平台SDK
    ],
    
    zip_safe=True,  # 允许以zip压缩格式安装包（ROS2推荐设置）
    
    # 包的维护者信息
    maintainer='bao',
    maintainer_email='bao@example.com',
    
    # 包的描述信息
    description='百度语音识别ROS2节点，将麦克风音频转换为文本',
    license='Apache License 2.0',  # 包的开源许可证
    
    # 测试依赖项（用于开发阶段）
    # 注意：setuptools可能不识别此选项，会产生警告
    # 建议改用extras_require={'test': ['pytest']}
    extras_require={'test': ['pytest']},
    
    # 定义可执行节点（ROS2命令行工具可直接运行）
    entry_points={
        'console_scripts': [
            # 格式：'命令名称 = 包名.模块名:入口函数'
            'baidu_asr_node = baidu_asr.baidu_asr_node:main'
        ],
    },
)