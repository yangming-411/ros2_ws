from setuptools import setup, find_packages

package_name = 'tts_service'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    # 添加ROS2和百度TTS服务所需的依赖
    install_requires=[
        'setuptools',
        'rclpy',                # ROS2 Python客户端库
        'std_msgs',             # ROS2标准消息类型
        'audio_msgs',           # 音频消息类型
        'requests',             # HTTP请求库，用于调用百度API
    ],
    zip_safe=True,
    maintainer='bao',
    maintainer_email='bao@todo.todo',
    # 更新包描述信息
    description='ROS2节点，用于连接百度TTS服务',
    # 指定开源许可证
    license='Apache License 2.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'tts_node = tts_service.tts_node:main'
        ],
    },
)
    