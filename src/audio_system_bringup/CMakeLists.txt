cmake_minimum_required(VERSION 3.8)
project(audio_system_bringup)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 1. 仅保留必要的CMake依赖
find_package(ament_cmake REQUIRED)

# 2. 移除所有Python包的find_package调用
# 错误行：find_package(audio_record REQUIRED)
# 错误行：find_package(audio_play REQUIRED)
# 错误行：find_package(ai_robot REQUIRED)

# 3. 安装launch文件
install(
  DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

# 4. 测试配置
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

# 5. 标记包为ament包
ament_package()