/*
 *  Copyright (c) 2012 The WebRTC project authors. All Rights Reserved.
 *
 *  Use of this source code is governed by a BSD-style license
 *  that can be found in the LICENSE file in the root of the source
 *  tree. An additional intellectual property rights grant can be found
 *  in the file PATENTS.  All contributing project authors may
 *  be found in the AUTHORS file in the root of the source tree.
 */

#ifndef MODULES_AUDIO_DEVICE_AUDIO_DEVICE_IMPL_H_
#define MODULES_AUDIO_DEVICE_AUDIO_DEVICE_IMPL_H_

#if defined(WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE)

#include <cstdint>
#include <memory>

#include "absl/base/nullability.h"
#include "api/audio/audio_device.h"
#include "api/audio/audio_device_defines.h"
#include "api/environment/environment.h"
#include "api/scoped_refptr.h"
#include "modules/audio_device/audio_device_buffer.h"

namespace webrtc {

class AudioDeviceGeneric;

class AudioDeviceModuleImpl : public AudioDeviceModuleForTest {
 public:
  enum PlatformType {
    kPlatformNotSupported = 0,
    kPlatformWin32 = 1,
    kPlatformWinCe = 2,
    kPlatformLinux = 3,
    kPlatformMac = 4,
    kPlatformAndroid = 5,
    kPlatformIOS = 6,
    // Fuchsia isn't fully supported, as there is no implementation for
    // AudioDeviceGeneric which will be created for Fuchsia, so
    // `CreatePlatformSpecificObjects()` call will fail unless usable
    // implementation will be provided by the user.
    kPlatformFuchsia = 7,
  };

  static absl_nullable scoped_refptr<AudioDeviceModuleImpl> Create(
      const Environment& env,
      AudioLayer audio_layer);

  AudioDeviceModuleImpl(const Environment& env, AudioLayer audio_layer);
  // If `create_detached` is true, created ADM can be used on another thread
  // compared to the one on which it was created. It's useful for testing.
  AudioDeviceModuleImpl(const Environment& env,
                        AudioLayer audio_layer,
                        std::unique_ptr<AudioDeviceGeneric> audio_device,
                        bool create_detached);
  ~AudioDeviceModuleImpl() override;

  int32_t CheckPlatform();
  int32_t CreatePlatformSpecificObjects(const Environment& env);
  int32_t AttachAudioBuffer();

  // Retrieve the currently utilized audio layer
  int32_t ActiveAudioLayer(AudioLayer* absl_nonnull audioLayer) const override;

  // Full-duplex transportation of PCM audio
  int32_t RegisterAudioCallback(
      AudioTransport* absl_nullable audioCallback) override;

  // Main initializaton and termination
  int32_t Init() override;
  int32_t Terminate() override;
  bool Initialized() const override;

  // Device enumeration
  int16_t PlayoutDevices() override;
  int16_t RecordingDevices() override;
  // A null name returns an error. The GUID output is optional.
  int32_t PlayoutDeviceName(uint16_t index,
                            char name[absl_nullable kAdmMaxDeviceNameSize],
                            char guid[absl_nullable kAdmMaxGuidSize]) override;
  int32_t RecordingDeviceName(uint16_t index,
                              char name[absl_nullable kAdmMaxDeviceNameSize],
                              char guid[absl_nullable kAdmMaxGuidSize]) override;

  // Device selection
  int32_t SetPlayoutDevice(uint16_t index) override;
  int32_t SetPlayoutDevice(WindowsDeviceType device) override;
  int32_t SetRecordingDevice(uint16_t index) override;
  int32_t SetRecordingDevice(WindowsDeviceType device) override;

  // Audio transport initialization
  int32_t PlayoutIsAvailable(bool* absl_nonnull available) override;
  int32_t InitPlayout() override;
  bool PlayoutIsInitialized() const override;
  int32_t RecordingIsAvailable(bool* absl_nonnull available) override;
  int32_t InitRecording() override;
  bool RecordingIsInitialized() const override;

  // Audio transport control
  int32_t StartPlayout() override;
  int32_t StopPlayout() override;
  bool Playing() const override;
  int32_t StartRecording() override;
  int32_t StopRecording() override;
  bool Recording() const override;

  // Audio mixer initialization
  int32_t InitSpeaker() override;
  bool SpeakerIsInitialized() const override;
  int32_t InitMicrophone() override;
  bool MicrophoneIsInitialized() const override;

  // Speaker volume controls
  int32_t SpeakerVolumeIsAvailable(bool* absl_nonnull available) override;
  int32_t SetSpeakerVolume(uint32_t volume) override;
  int32_t SpeakerVolume(uint32_t* absl_nonnull volume) const override;
  int32_t MaxSpeakerVolume(uint32_t* absl_nonnull maxVolume) const override;
  int32_t MinSpeakerVolume(uint32_t* absl_nonnull minVolume) const override;

  // Microphone volume controls
  int32_t MicrophoneVolumeIsAvailable(bool* absl_nonnull available) override;
  int32_t SetMicrophoneVolume(uint32_t volume) override;
  int32_t MicrophoneVolume(uint32_t* absl_nonnull volume) const override;
  int32_t MaxMicrophoneVolume(uint32_t* absl_nonnull maxVolume) const override;
  int32_t MinMicrophoneVolume(uint32_t* absl_nonnull minVolume) const override;

  // Speaker mute control
  int32_t SpeakerMuteIsAvailable(bool* absl_nonnull available) override;
  int32_t SetSpeakerMute(bool enable) override;
  int32_t SpeakerMute(bool* absl_nonnull enabled) const override;

  // Microphone mute control
  int32_t MicrophoneMuteIsAvailable(bool* absl_nonnull available) override;
  int32_t SetMicrophoneMute(bool enable) override;
  int32_t MicrophoneMute(bool* absl_nonnull enabled) const override;

  // Stereo support
  int32_t StereoPlayoutIsAvailable(bool* absl_nonnull available) const override;
  int32_t SetStereoPlayout(bool enable) override;
  int32_t StereoPlayout(bool* absl_nonnull enabled) const override;
  int32_t StereoRecordingIsAvailable(
      bool* absl_nonnull available) const override;
  int32_t SetStereoRecording(bool enable) override;
  int32_t StereoRecording(bool* absl_nonnull enabled) const override;

  // Delay information and control
  int32_t PlayoutDelay(uint16_t* absl_nonnull delayMS) const override;

  bool BuiltInAECIsAvailable() const override;
  int32_t EnableBuiltInAEC(bool enable) override;
  bool BuiltInAGCIsAvailable() const override;
  int32_t EnableBuiltInAGC(bool enable) override;
  bool BuiltInNSIsAvailable() const override;
  int32_t EnableBuiltInNS(bool enable) override;

  // Play underrun count.
  int32_t GetPlayoutUnderrunCount() const override;

#if defined(WEBRTC_IOS)
  int GetPlayoutAudioParameters(
      AudioParameters* absl_nonnull params) const override;
  int GetRecordAudioParameters(
      AudioParameters* absl_nonnull params) const override;
#endif  // WEBRTC_IOS

  AudioDeviceBuffer* absl_nonnull GetAudioDeviceBuffer() {
    return &audio_device_buffer_;
  }

  int RestartPlayoutInternally() override { return -1; }
  int RestartRecordingInternally() override { return -1; }
  int SetPlayoutSampleRate(uint32_t /* sample_rate */) override { return -1; }
  int SetRecordingSampleRate(uint32_t /* sample_rate */) override { return -1; }

 private:
  PlatformType Platform() const;
  AudioLayer PlatformAudioLayer() const;

  AudioLayer audio_layer_;
  PlatformType platform_type_ = kPlatformNotSupported;
  bool initialized_ = false;
  AudioDeviceBuffer audio_device_buffer_;
  std::unique_ptr<AudioDeviceGeneric> audio_device_;
};

}  // namespace webrtc

#endif  // defined(WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE)

#endif  // MODULES_AUDIO_DEVICE_AUDIO_DEVICE_IMPL_H_
