from setuptools import find_packages, setup

package_name = 'llm_service'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    # 添加运行时依赖（原文件缺少）
    install_requires=[
        'setuptools',  # 包管理工具
        'rclpy',       # ROS2 Python客户端库
        'requests',    # HTTP请求库，用于调用DeepSeek API
    ],
    zip_safe=True,
    maintainer='bao',
    maintainer_email='bao@todo.todo',
    # 完善包描述信息
    description='ROS2节点与DeepSeek大语言模型API交互，处理语音文本并生成回复',
    # 指定开源许可证
    license='Apache License 2.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'llm_node = llm_service.llm_node:main'
        ],
    },
)    