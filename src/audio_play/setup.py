from setuptools import find_packages, setup


package_name = 'audio_play'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/play.launch.py']), 
    ],
    install_requires=[
        'setuptools',
        'rclpy',
        'audio_msgs',
        'sounddevice',
        'numpy'
    ],
    zip_safe=True,
    maintainer='bao',
    maintainer_email='bao@todo.todo',
    description='音频播放包',
    license='TODO: License declaration',
    
    entry_points={
        'console_scripts': [
            'play_node = audio_play.play_node:main',
        ],
    },
)