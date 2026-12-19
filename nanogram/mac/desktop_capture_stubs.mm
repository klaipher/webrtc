/*
 *  Nanogram: the Mac build compiles no screen or window capturer of its own.
 *
 *  Upstream's ScreenCapturerMac, DesktopFrameCGImage, DesktopFrameProvider and WindowCapturerMac grab pixels with
 *  CGDisplayStream, CGWindowListCreateImage and CGDisplayCreateImage, which are obsoleted in macOS 15 ("Please use
 *  ScreenCaptureKit instead"), so they cannot be compiled for the app's deployment target (macOS 26). tgcalls takes the
 *  picker tiles, the live preview and the screen share through ScreenCaptureKit itself (ScreenCaptureKitThumbnailer,
 *  ScreenCaptureKitCapturer), and lists displays and windows with GetWindowList and CGGetActiveDisplayList.
 *
 *  This file replaces screen_capturer_darwin.mm and window_capturer_mac.mm, which defined the two factory functions
 *  DesktopCapturer::CreateWindowCapturer / CreateScreenCapturer / CreateGenericCapturer end in. The upstream sources are
 *  untouched; only the Mac CMake list names this file instead of them. The ScreenCaptureKit capturer of this tree
 *  (mac/screen_capturer_sck.mm, off unless a caller turns allow_sck_capturer on) still works through the screen factory.
 */

#include <memory>

#include "modules/desktop_capture/desktop_capture_options.h"
#include "modules/desktop_capture/desktop_capturer.h"
#include "modules/desktop_capture/mac/screen_capturer_sck.h"

namespace webrtc {

// static
std::unique_ptr<DesktopCapturer> DesktopCapturer::CreateRawScreenCapturer(
    const DesktopCaptureOptions& options) {
  if (options.allow_sck_capturer()) {
    // nullptr on systems without ScreenCaptureKit.
    return CreateScreenCapturerSck(options);
  }
  return nullptr;
}

// static
std::unique_ptr<DesktopCapturer> DesktopCapturer::CreateRawWindowCapturer(
    const DesktopCaptureOptions& options) {
  return nullptr;
}

}  // namespace webrtc
