// NOLINT: This file starts with a BOM since it contain non-ASCII characters
// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from audio_msgs:msg/AudioData.idl
// generated code does not contain a copyright notice

#ifndef AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__STRUCT_H_
#define AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'data'
#include "rosidl_runtime_c/primitives_sequence.h"

/// Struct defined in msg/AudioData in the package audio_msgs.
/**
  * AudioData.msg
 */
typedef struct audio_msgs__msg__AudioData
{
  /// 采样率 (Hz)
  uint32_t sample_rate;
  /// 声道数
  uint8_t channels;
  /// 位深度 (例如: 16 for int16)
  uint8_t bit_depth;
  /// 音频数据 (字节数组)
  rosidl_runtime_c__uint8__Sequence data;
} audio_msgs__msg__AudioData;

// Struct for a sequence of audio_msgs__msg__AudioData.
typedef struct audio_msgs__msg__AudioData__Sequence
{
  audio_msgs__msg__AudioData * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} audio_msgs__msg__AudioData__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__STRUCT_H_
