// generated from rosidl_generator_cpp/resource/idl__builder.hpp.em
// with input from audio_msgs:msg/AudioData.idl
// generated code does not contain a copyright notice

#ifndef AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__BUILDER_HPP_
#define AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__BUILDER_HPP_

#include <algorithm>
#include <utility>

#include "audio_msgs/msg/detail/audio_data__struct.hpp"
#include "rosidl_runtime_cpp/message_initialization.hpp"


namespace audio_msgs
{

namespace msg
{

namespace builder
{

class Init_AudioData_data
{
public:
  explicit Init_AudioData_data(::audio_msgs::msg::AudioData & msg)
  : msg_(msg)
  {}
  ::audio_msgs::msg::AudioData data(::audio_msgs::msg::AudioData::_data_type arg)
  {
    msg_.data = std::move(arg);
    return std::move(msg_);
  }

private:
  ::audio_msgs::msg::AudioData msg_;
};

class Init_AudioData_bit_depth
{
public:
  explicit Init_AudioData_bit_depth(::audio_msgs::msg::AudioData & msg)
  : msg_(msg)
  {}
  Init_AudioData_data bit_depth(::audio_msgs::msg::AudioData::_bit_depth_type arg)
  {
    msg_.bit_depth = std::move(arg);
    return Init_AudioData_data(msg_);
  }

private:
  ::audio_msgs::msg::AudioData msg_;
};

class Init_AudioData_channels
{
public:
  explicit Init_AudioData_channels(::audio_msgs::msg::AudioData & msg)
  : msg_(msg)
  {}
  Init_AudioData_bit_depth channels(::audio_msgs::msg::AudioData::_channels_type arg)
  {
    msg_.channels = std::move(arg);
    return Init_AudioData_bit_depth(msg_);
  }

private:
  ::audio_msgs::msg::AudioData msg_;
};

class Init_AudioData_sample_rate
{
public:
  Init_AudioData_sample_rate()
  : msg_(::rosidl_runtime_cpp::MessageInitialization::SKIP)
  {}
  Init_AudioData_channels sample_rate(::audio_msgs::msg::AudioData::_sample_rate_type arg)
  {
    msg_.sample_rate = std::move(arg);
    return Init_AudioData_channels(msg_);
  }

private:
  ::audio_msgs::msg::AudioData msg_;
};

}  // namespace builder

}  // namespace msg

template<typename MessageType>
auto build();

template<>
inline
auto build<::audio_msgs::msg::AudioData>()
{
  return audio_msgs::msg::builder::Init_AudioData_sample_rate();
}

}  // namespace audio_msgs

#endif  // AUDIO_MSGS__MSG__DETAIL__AUDIO_DATA__BUILDER_HPP_
