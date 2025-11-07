from setuptools import find_packages, setup

package_name = 'audio_record'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/record.launch.py']),
    ],
    install_requires=[
        'setuptools',
        'rclpy',           # 新增：ROS 2 Python客户端库
        'audio_msgs',      # 新增：依赖你的音频消息包
        'sounddevice',     # 新增：音频设备操作库
        'numpy'            # 新增：数值计算库
    ],
    zip_safe=True,
    maintainer='bao',
    maintainer_email='bao@todo.todo',
    description='音频采集包',
    license='TODO: License declaration',
    
    entry_points={
        'console_scripts': [
            'record_node = audio_record.record_node:main',  # 新增：节点入口
        ],
    },
)