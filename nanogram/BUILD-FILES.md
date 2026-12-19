# Which files each platform compiles

One source tree, three build systems. The lists in `nanogram/build-files/` are generated, not hand-kept:

```
python3 -I nanogram/gen_build_lists.py mac                                  > build-files/mac-cmake.txt
python3 -I nanogram/gen_build_lists.py android <app>/jni/voip/CMakeLists.txt > build-files/android-cmake.txt
python3 -I nanogram/gen_build_lists.py ios     <app>/third-party/webrtc/BUILD > build-files/ios-bazel.txt
```

A list holds the source files (`.c .cc .cpp .mm .m .S .inc`) that platform's build file names, as paths
relative to this repository. Conditionals (`select()`, CMake `if`, `remove_target_sources`) are not evaluated, so
a list is the superset a platform can compile. Entries that are not tracked here (abseil, libsrtp, crc32c,
libyuv, system libraries) are printed to stderr by the script and are not listed.

| Platform | Build file | Sources | List |
|---|---|---|---|
| macOS | `CMakeLists.txt` + `cmake/*.cmake` (this repository) | 1,420 (M159; with the optional dav1d decoder) | `build-files/mac-cmake.txt` |
| Android | `TMessagesProj/jni/voip/CMakeLists.txt` (app) | 1,343 (M123 list) | `build-files/android-cmake.txt` |
| iOS | `third-party/webrtc/BUILD` (app) | 1,288 (M123 list; the 13.5 M159 BUILD names 1,252) | `build-files/ios-bazel.txt` |

The macOS list is M159's (regenerated from the M159 CMake lists). The iOS and Android lists in `build-files/`, the
common file and the counts below are still the M123 ones; regenerate them (and `common-all-three.txt`, the files in
all three lists) once Android's M159 list is in this form.

1,115 files are compiled by all three (`build-files/common-all-three.txt`, M123). The platform-only parts (M123):

- **iOS only (9)**: UIKit/Metal views and `UIDevice` helpers under `sdk/objc` (7), and the two
  `api/task_queue/default_task_queue_factory_*libevent*.cc` files the iOS BUILD names (the iOS build uses the GCD task queue).
- **macOS only (164)**: `modules/desktop_capture` (100; the list includes the Windows and Linux entries behind
  CMake conditions), the macOS and desktop audio/video-capture backends, `sdk/objc` AppKit pieces.
- **Android only (195, M123 count)**: `sdk/android` JNI and native API (85), the iSAC codec (62; gone in M159), the legacy
  audio device (moved to the Android app for M159),
  `rtc_base/ifaddrs_android.cc`, test utilities
  (`virtual_socket_server`, `nat_*`, `fake_clock`, ...), `audio/voip`.

## macOS: no screen or window capturer of our own

The macOS list does not contain `mac/screen_capturer_mac.mm`, `mac/desktop_frame_cgimage.mm`, `mac/desktop_frame_provider.mm`,
`mac/desktop_frame_utils.cc`, `screen_capturer_darwin.mm` and `window_capturer_mac.mm`: they grab pixels with
CGDisplayStream, CGWindowListCreateImage and CGDisplayCreateImage, which are obsoleted in macOS 15, so the Mac build can be
compiled for macOS 26. `nanogram/mac/desktop_capture_stubs.mm` defines the two factory functions they used to define
(`CreateRawScreenCapturer` returns the ScreenCaptureKit capturer only when the caller turns it on, `CreateRawWindowCapturer`
returns null). `mac/screen_capturer_sck.mm`, `mac/desktop_frame_iosurface.mm` and the window list helpers stay. tgcalls takes
tiles, preview and sharing through ScreenCaptureKit itself. `nanogram/test_mac_no_legacy_capture.py` guards the list. The
iOS and Android lists have no desktop-capture files and are unchanged.

## Per-platform build settings (what is not in the file lists)

- **Stale for M159.** The lists in `build-files/` and the CMake source lists were generated for M123. Since the
  M159 merge (sync-13.5) they must be regenerated from the M159 app build files before the Mac or Android pin
  moves; `WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE` is needed wherever `audio_device_impl.cc` is compiled (Mac, Android).
- **Defines.** `WEBRTC_USE_H264` on every platform that links FFmpeg (M159 has no `WEBRTC_USE_H264_DECODER` gate;
  the FFmpeg decoder is built whenever `WEBRTC_USE_H264` is). Android adds `WEBRTC_ANDROID WEBRTC_LINUX WEBRTC_POSIX`, and
  drops `WEBRTC_HAVE_USRSCTP`, `__Userspace__`, `SCTP_*` (usrsctp is not part of any build any more).
- **Include roots.** The repository root, plus: `third_party/abseil-cpp` (klaipher/abseil-cpp `nanogram`: d9b93ccc + Telegram-iOS 13.5 options.h),
  `third_party/sframe`, `third_party/sframe/src/include` (cisco/sframe 6a37f061 includes `<namespace.h>` and
  `<sframe/...>`; build it with `-DBORINGSSL` against BoringSSL), `third_party/libsrtp/include`, `third_party/libsrtp/crypto/include`, `third_party/libsrtp_config` (the one
  `config.h`, needs `-DHAVE_CONFIG_H`), `third_party/crc32c/src/include`, (there is no libevent: Android uses the stdlib task queue, `task_queue_stdlib.cc`). Android also needs `nanogram/android-generated` as an include root (the generated headers include `third_party/jni_zero/...`, which resolves from the repository root).
- **Prefixes the sources use.** `third_party/ffmpeg/<libav*>/...`, `third_party/openh264/src/codec/api/wels/...`,
  `third_party/opus/src/include/...`, `third_party/libyuv/include/libyuv/...`. macOS builds symlinks for them in the
  build tree (`cmake/nanogram_shims.cmake`); Bazel and Android map the same prefixes in their own files.
- **libyuv** is not in this repository: every consumer points at the one libyuv the apps pin, klaipher/libyuv `nanogram` (947f5326 = upstream 0b8dd231 minus the Bazel files).
  Its AArch64 Neon kernels need `-march=armv8-a+dotprod+i8mm` and `LIBYUV_DISABLE_SVE`/`LIBYUV_DISABLE_SME`.
- **abseil** `ABSL_ATTRIBUTE_LIFETIME_BOUND`: if Apple Clang rejects it, `nanogram/apply_abseil_workaround.sh`
  builds a patched copy (see NANOGRAM-CHANGES.md).
- **x86 AVX2** (Android x86/x86_64 only): the Android app used to comment the AVX2 dispatch out of six sources
  because it did not pass `-mavx2 -mfma`; those edits are not carried. Compile the `*_avx2.cc` files with
  `-mavx2 -mfma`, as upstream does. arm64 and arm64-v8a are unaffected.
- **Generated files.** `experiments/registered_field_trials.h` comes from `experiments/field_trials.py header`
  (CMake does this for macOS; Android's committed copy is byte-identical to the output). Android's JNI headers are
  carried in `nanogram/android-generated/` (see its README).

## Android Java source directories (Gradle `srcDirs`, tests excluded)

- `sdk/android/api`
- `sdk/android/src/java`
- `rtc_base/java/src`
- `third_party/jni_zero/java/src` (the jni_zero runtime)
- `nanogram/android-generated/java` (generated `*Jni.java`, `GEN_JNI.java` and enums)

M159's Java plus Telegram's four crash guards; nothing here imports app classes. `org.webrtc.voiceengine` (the legacy
audio device's Java) lives in the Android app, with its native side (`jni/voip/legacy_adm`), as in Telegram-Android.
