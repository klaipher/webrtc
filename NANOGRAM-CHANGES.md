# How this WebRTC tree differs from Telegram's M159

Upstream: https://github.com/ali-fareed/webrtc, branch `telegram-m159`, the tree Telegram-iOS 13.5 builds
(f52456fd65: WebRTC main a9a462f42 of 2026-11-09 plus Telegram's nine `TGCALLS PATCH`/`TGCALLS SEAM` commits). Ours:
branch `nanogram` (the old name `nanogram-security-fixes` stays as an alias until every consumer pin has moved). Until
13.2 the base was the `M123` branch (590a8b2); the 13.5 sync (branch `sync-13.5`) merges f52456fd65 into it as a merge,
not a rebase, with 590a8b2 as the merge base, so Telegram's own decisions on its old M123 patches win and only the
differences below are ours. It is the one WebRTC source for Nanogram iOS, macOS and Android. History:
[CHANGELOG.md](CHANGELOG.md). Build files per platform: [nanogram/BUILD-FILES.md](nanogram/BUILD-FILES.md).
Format: docs/fork-records.md in klaipher/nanogram.

### Empty members in the macOS WebRTC archive
- What: The Apple CMake merge omits arm64 Mach-O members containing an empty text section and a single local assembler
  label. `libtool` still builds the archive and its symbol index.
- Why: Clang emits these empty objects for inactive WebRTC, Abseil and libyuv translation units. The merged archive
  does not need them.
- Where: `cmake/libabsl.cmake`, `nanogram/merge_apple_archives.py` (`4bafb53`).
- Upstream: partly. The filter applies to Apple static archives, and the integration targets Nanogram's archive merge.
- Sync: Run `python3 -m unittest discover -s nanogram -p test_merge_apple_archives.py` and inspect Apple packaging
  diagnostics after updating the toolchain or an input library. The filter preserves unfamiliar object layouts.

### Pointer contracts in WebRTC headers
- What: Annotate raw pointers, audio device output arrays and proxy declarations with the existing Abseil
  nullability types.
- Why: Apple Clang checks pointer declarations in headers that already contain nullability annotations.
- Where: `api/`, `audio/`, `call/`, `logging/`, `media/`, `modules/`, `p2p/`, `pc/`, `rtc_base/`, and `video/`
  (`76f244d`, `a3c4c0b`, `e70985b`, `5758820`, `3acb9b9`, `c457a68`, `7396e9f`, `d6f2822`, `1ba1018`, `c3cefd3`,
  `e3e561f`).
- Upstream: yes, the annotations describe existing pointer contracts and use Abseil compiler feature checks.
- Sync: Build the shared WebRTC target with the platform toolchain and check its compiler output for
  `-Wnullability-completeness` and `-Wnullability-completeness-on-arrays`, including declarations expanded from
  `pc/proxy.h` and the output arrays in `modules/audio_device/audio_device_impl.h`.

### On-demand iOS Metal drawing
- What: The iOS Metal renderer coalesces frame notifications on the main queue and keeps the timed render loop paused.
- Why: Avoid empty draws between video frames. A decoder thread can publish the latest frame without calling UIKit.
- Where: `sdk/objc/components/renderer/metal/RTCMTLVideoView.m` (`8224d3b6d`).
- Upstream: yes, the change is local to Apple platforms.
- Sync: Run RTCMTLVideoView_xctest.m and check that enabling the view leaves the Metal timer paused, including after layout and window changes.

### Dependencies: pinned as submodules (abseil from klaipher/abseil-cpp, the rest official)
- What: `.gitmodules` pins each library once (shallow): abseil-cpp from klaipher/abseil-cpp `nanogram` (d9b93ccc,
  2026-11-03, the revision Chromium vendors for WebRTC M159 and Telegram-iOS 13.5 ships, plus its `options.h`;
  e1105dd0),
  the others official: cisco/libsrtp v2.8.3 (64e5ecf1), google/crc32c
  21fc8ef3, cisco/sframe 6a37f061 (the revision M159's `DEPS` pins; no release contains it). Glue carried here:
  `third_party/libsrtp_config/config.h` (GCM, OPENSSL, CPU_CISC, version 2.8.3) and `third_party/sframe/namespace.h`
  (Chromium's, names the namespace `sframe`; blob-identical to the one Telegram-iOS vendors). Snapshots under
  `third_party/`: pffft, rnnoise (the Chromium VAD weights), jni_zero. usrsctp and libevent are gone.
- Why: a fix in shared native code has to land once and reach every app; the apps build these instead of their own
  vendored copies.
- Differences from Telegram-iOS 13.5's vendored copies: abseil is klaipher/abseil-cpp branch `nanogram` = d9b93ccc
  plus two commits in `absl/base/options.h` (a416010e `ABSL_OPTION_HARDENED 1`, 542527d7
  `ABSL_OPTION_USE_STD_SOURCE_LOCATION 0`) and the fork's two record files; `options.h` is blob-identical (332ab13c)
  to Telegram-iOS 13.5's and to Telegram for macOS 13.4.0's (tg_owt 33fb26b6, `deps/abseil-cpp`). Upstream abseil
  defaults to 0 and 2, and `options.h` is a plain `#define` with no compile-time override, so a fork is the one-source
  way for all three apps. Not taken from Chromium's patches: the `[[deprecated]]` removals (`macros.h`
  `ABSL_DEPRECATE_AND_INLINE`, `mutex.h`, `escaping.h`, `variant.h`, `type_traits.h`, `utility.h`; warnings only,
  every consumer builds with `-w`), the unprefixed dynamic annotations (no users), and the `attributes.h` rewrites of
  `NORETURN`, `RETURNS_NONNULL`, `MUST_USE_RESULT` and `FALLTHROUGH` (no users in WebRTC or tgcalls). Hardened mode
  keeps `ABSL_HARDENING_ASSERT` checks under `NDEBUG` (`absl::Span`, `InlinedVector`, `FixedArray`, swisstable and
  btree iterators, `AnyInvocable` use-after-move, `ABSL_UNREACHABLE`, `down_cast`): an out-of-bounds access aborts the
  app instead of reading or writing past the buffer, at a small runtime cost. Telegram-Android 13.4.4 (ff8d2918)
  builds pristine abseil d9b93ccc with hardening off, so on Android hardening is a deliberate difference from
  Telegram's own app.
  libsrtp is v2.8.3 where Telegram ships v2.8.0: 2.8.2 adds the RTP unprotect length check
  (3adaf11: a short AES-GCM packet with MKI wrapped the length and the decrypt read past the buffer) and the cryptex
  API fixes of 2.8.1; 2.8.3 (#857) rejects cryptex together with RFC 6904 header encryption in `srtp_unprotect_aead`
  (the header walk read past the packet). crc32c stays at 21fc8ef3 as in Telegram-iOS 13.5 (M159's `DEPS` names
  2bbb3be4; no app ships it).
- Upstream: n/a. Sync: compare each pin with what the Telegram-iOS release vendors under `third-party/webrtc/` and
  with M159's `DEPS`; the Apple Clang lifetimebound fallback (`patches/abseil-20260817-disable-lifetimebound.patch`,
  `nanogram/apply_abseil_workaround.sh`) applies unchanged to d9b93ccc and is off by default.

### One source for iOS, macOS and Android (2026-11)
- What: this tree carries what the three apps used to keep apart.
  - macOS (from klaipher/tg_owt `nanogram-mac`): audio device (device UID into the `guid` argument, no key-state
    polling via `AudioDeviceMacOptions`, no MacBook-Pro pan-right mixdown), Metal renderer on the main display's GPU
    (`TARGET_OS_OSX`), the BasicIceController comparator fix, the empty-rect check in the desktop differ, the
    non-DCHECK `ExpectationToString`, `loss_based_bwe_v2.h`'s `Config()` and two includes, and the CMake build at the
    root (`CMakeLists.txt`, `cmake/`). The OpenSSL accessor change, the timer clamp in `audio_device_buffer.cc` and
    the other include fixes are no longer differences: M159 has its own.
  - Android: Telegram-Android 13.4's M159 Android port. The Android Java (`sdk/android`, `rtc_base/java`) is M159's,
    as f52456fd65 has it, plus Telegram's five patches (marked `// Telegram:`: `Camera2Session` capture errors,
    `SurfaceTextureHelper.updateTexImage`, `YuvConverter.convert`, `AndroidVideoDecoder.copyI420Buffer`, and
    `HardwareVideoEncoder.encodeTextureBuffer`, which binds its own EGL surface for each simulcast layer); the jni_zero
    runtime (`third_party/jni_zero`, C++ and Java) and the generated JNI glue (`nanogram/android-generated`, headers and
    Java) are Telegram-Android 13.4's. The M123-era Android pieces Telegram moved out of WebRTC for M159 are gone from
    this tree as well: the legacy Java/OpenSL ES audio device (`modules/audio_device/android`, its `audio_device_impl`
    wiring, the screen-audio `AudioLayer` values, JVM thread tracking, `org.webrtc.voiceengine`), iSAC and
    `common_types.h`. The Android app carries the legacy audio device itself, as Telegram-Android does
    (`TMessagesProj/jni/voip/legacy_adm`, `org.webrtc.voiceengine` in the app).
- Why: a fix in shared native code has to land once and reach every app.
- Where: see the commits since 779c4aa7 on `nanogram`.
- Upstream: no.
- Sync: the Mac CMake lists (`CMakeLists.txt`, `cmake/*.cmake`, `build-files/mac-cmake.txt`) are M159's (branch
  `mac-m159-cmake`, not yet built); `android-cmake.txt`, `ios-bazel.txt` and `common-all-three.txt` are still M123 lists
  to regenerate (`gen_build_lists.py`) before the Android pin moves. The Mac build keeps
  `WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE` for `audio_device_impl.cc` and now builds Cisco's SFrame (`cmake/libsframe.cmake`). Android
  follows Telegram-Android's own M159 source list (`TMessagesProj/jni/voip/webrtc_sources.cmake` there). On a WebRTC
  update take Telegram-Android's Java, jni_zero and generated glue again and re-check the five patches.
- Behaviour jumps to test: WebRTC M123 -> M159 on every platform (call matrix: 1:1 and group calls, SRTP incl. GCM,
  H.264/H.265/VP8/VP9/AV1, data channels, reflector candidates, iOS/Mac audio devices); libsrtp 2.5.0 -> 2.8.3; abseil
  20260817.0 -> d9b93ccc; Apple Clang vs `ABSL_ATTRIBUTE_LIFETIME_BOUND`; abseil hardened mode (absl bounds and iterator
  errors trap).
- Not carried, on purpose: Windows/Linux/FreeBSD desktop-app edits, the system-libsrtp option, Telegram's `FileLog`
  debug counters, Android's commented-out AVX2 dispatch (use `-mavx2 -mfma`), the debug-log hunks (M159 has none),
  the `absl::Nonnull` -> `absl_nonnull` rewrite (M159 uses `absl_nonnull` itself), Android's H.265 parser bounds
  checks (M159 replaced Telegram's H.265 parser with WebRTC's, which range-checks the same fields).

### OpenH264 encoder messages to the WebRTC log
- What: `H264EncoderImpl` sets `ENCODER_OPTION_TRACE_CALLBACK`, so OpenH264's messages go to `RTC_LOG` (errors as
  `LS_ERROR`, the rest as `LS_VERBOSE`) instead of stderr.
- Where: `modules/video_coding/codecs/h264/h264_encoder_impl.cc`.
- Why: from desktop-app/tg_owt (2026-11-04 port); the other eleven fixes of that port are in M159 (byte-identical code
  or WebRTC's own version with its own tests), so they are no longer differences.
- Upstream: tg_owt only.

### macOS capture ignores empty input buffers (2026-12-06)
- What: `AudioDeviceMac::implInDeviceIOProc` returns 0 when the input `AudioBufferList` has no buffer
  (`mNumberBuffers == 0`) or its buffer has no data (`mData == NULL`), after the stop and `_recording` checks.
- Where: `modules/audio_device/mac/audio_device_mac.cc`.
- Why: a device can call the IOProc with an empty list; the copy into the capture ring buffer then read a null or
  missing buffer and crashed the call.
- Upstream: Telegram's tg_owt `macos-m159` 5f2a66e2 (Telegram for macOS 13.4.0; be15cd19 in its M122 tree), byte for
  byte; not in WebRTC or `telegram-m159`. Sync: drop when the base carries the same check.

### CMake libyuv list follows the single libyuv
- What: `cmake/libyuv.cmake` no longer names `include/libyuv/macros_msa.h` and `source/{compare,rotate,row,scale}_msa.cc`, and the remove_target_sources block for them is gone.
- Why: libyuv 947f5326 (klaipher/libyuv, used through TG_OWT_LIBYUV_DIR by the Mac build) has no MSA files; `remove_target_sources` only marks them header-only, CMake still needs them to exist, so configure failed.

### abseil archives merged into libtg_owt.a (Apple)
- What: after `tg_owt` is built, a POST_BUILD step runs `libtool -static` over `libtg_owt.a` plus every abseil STATIC archive reachable from the target list in `cmake/libabsl.cmake`. Option `TG_OWT_MERGE_ABSEIL=OFF` skips it.
- Why: tg_owt compiled abseil into `libtg_owt.a` (OBJECT library). With the official abseil as its own CMake project the archives are separate, and the Mac app links only `libtg_owt.a`, so abseil symbols (Mutex, raw_logging, strings) would be undefined.
- Where: `cmake/libabsl.cmake` (`tg_owt_collect_absl_archives`). Android links into one .so and is unaffected.
- Upstream: no. Sync: none.
- To test: `nm -u` on the merged archive shows no `absl` symbols; the Mac app links.

### libevent removed, build lists regenerated
- What: `third_party/libevent` is deleted; `nanogram/build-files/*.txt` and `BUILD-FILES.md` are regenerated from the integrated app build files.
- Why: Android moved to the stdlib task queue, iOS never compiled libevent and the Mac never had it, so no app builds it. The lists were stale (libevent, `default_task_queue_factory_libevent.cc`, AVX2 and pffft/rnnoise lines).
- Upstream: no. Sync: re-run `gen_build_lists.py` as described in BUILD-FILES.md.

### Opus decoder complexity from WebRTC-Audio-OpusGeneratePlc
- What: with `WebRTC-Audio-OpusGeneratePlc/Enabled,complexity:N/`, `AudioDecoderOpusImpl` sets the Opus decoder
  complexity to N (`WebRtcOpus_DecoderSetComplexity`), read from the decoder's `FieldTrialsView` (M159 has no global
  field trials). At N >= 5 libopus conceals lost packets with its deep PLC when it has the neural weights (built in,
  as nanogram-deps' libopus has them, or given as `dnn_weights`). Without the parameter, or with 0, nothing changes.
  It runs after Telegram's DRED setup (`WebRtcOpus_DecoderEnableDred` sets 5): with DRED on, an N below 5 is ignored.
- Where: `modules/audio_coding/codecs/opus/audio_decoder_opus.cc`, `opus_interface.{h,cc}`.
- Why: tgcalls turns it on for 1:1 calls (`AudioLossPolicy.h`): at 15% loss PESQ 2.34 -> 2.97 on 14.0.0 in the CLI
  testbench, host CPU within noise. Telegram's M159 patch raises the complexity only together with DRED (group calls
  with weights), so 1:1 calls would otherwise get libopus's classic PLC.
- Upstream: no. Sync: keep it after the DRED block; drop it if Telegram's decoder ever raises the complexity for
  GeneratePlc on its own.

### Opus DRED only when asked for (2026-12-02)
- What: `modules/audio_coding/codecs/opus/audio_encoder_opus.cc`, `RecreateEncoderInstance`: `WebRtcOpus_SetDredDuration`
  runs only for a positive duration, and a refusal logs and leaves DRED off instead of `RTC_CHECK`.
- Why: Telegram's `TGCALLS PATCH: Opus DRED` checks the call unconditionally; all three apps build libopus with
  OPUS_DRED=OFF, which answers OPUS_UNIMPLEMENTED to every `OPUS_SET_DRED_DURATION`, so every encoder (every call)
  aborted.
- Upstream: Telegram builds libopus with DRED, so the check holds there. Sync: keep the guard (defensive; since
  2026-12-05 no app builds libopus without DRED).

### NetEq async-decoder support (TGCALLS PATCH, from tg_owt; 2026-12-05)
- What: `AudioDecoder::kTemporarilyUnavailable`/`kPayloadPending`, NetEq's startup queue, pending playout, held frames and
  arrival ticks (see CHANGELOG).
- Why: the Mac decodes remote Opus in its sandboxed helper; without this NetEq drops packets while the helper starts and
  counts a late decode as a decoder error.
- Where: `api/audio_codecs/audio_decoder.h`, `api/neteq/neteq_controller.h`, `modules/audio_coding/neteq/{neteq_impl.h,
  neteq_impl.cc, decision_logic.cc, packet_arrival_history.h, packet_arrival_history.cc}` and their unit tests. Upstream's
  code is marked `TGCALLS PATCH: async decoder`; our deviations `NANOGRAM PATCH: async decoder` (D1 ReceivedPacket on
  arrival, D2 receive time only for replays, D3 reinit before the RED/payload-type checks). The `DecodingError`
  expectation (`ErrorCode()` WillRepeatedly) is ours: tg_owt builds no gtests.
- Upstream: Telegram's tg_owt `macos-m159` (02724cfc, ef87ba83, 4538dd6c) on the same telegram-m159 base; not in WebRTC.
  One in-process difference remains from upstream's parse-before-DTMF order: a RED packet with Opus and an invalid DTMF
  event (unreachable in Telegram calls).
- Sync: when Telegram's M159 tree carries the same patch, keep D1-D3 or re-check with the Mac's `tests/neteq_inert.sh`.
  The VP8 QP hook (tg_owt 6b8027bb) is its own section below.

### Opus DRED with the weights compiled into libopus (2026-12-05)
- What: `WebRtcOpus_DnnWeightsBuiltIn()` (`opus_interface.{h,cc}`); with built-in weights `AudioEncoderOpusImpl` gives DRED
  to a positive `dred_duration_10ms` without a blob, and `AudioDecoderOpusImpl`/`WebRtcOpus_DecoderEnableDred` skip the blob
  check and `OPUS_SET_DNN_BLOB`.
- Why: all three apps build libopus with DRED and its weights compiled in (nanogram-deps `opus/opus-options.sh`), and such a
  libopus refuses a blob.
- Where: `modules/audio_coding/codecs/opus/{opus_interface.h,opus_interface.cc,audio_encoder_opus.cc,audio_decoder_opus.cc}`.
- Upstream: no; Telegram builds `USE_WEIGHTS_FILE` and passes the downloaded blob (kept). Sync: keep after the TGCALLS
  PATCH; the probe must stay a parse of a TOC-only packet.

### Decoder factories can skip the receive-side VP8 QP parse (2026-12-06)
- What: `VideoDecoderFactory::ShouldParseReceiveQp()` (virtual, `const`, true by default); `VideoReceiveStream2` parses
  the QP of a received VP8 frame (`vp8::GetQp`, for `OnPreDecode` stats) only when the stream's decoder factory returns
  true, and reports QP -1 otherwise.
- Where: `api/video_codecs/video_decoder_factory.h`, `video/video_receive_stream2.cc` (both blob-identical to tg_owt
  `macos-m159` after 6b8027bb).
- Why: the Mac decodes remote video in its sandboxed helper; with this its decoder factory can keep the app process from
  parsing remote VP8 bitstreams at all. A factory that does not override it behaves as before.
- Upstream: Telegram's tg_owt `macos-m159` 6b8027bb (the API half of 21dfc1e2 in its M122 tree); not in WebRTC or
  `telegram-m159`. Sync: keep the default true; drop when the base carries the same hook.

### A raised start bitrate seeds the loss-based BWE v2 estimate (2026-12-15)
- What: `SendSideBandwidthEstimation::SetBitrates` (the path of `Call::SetClientBitratePreferences` with a start bitrate) now calls
  `LossBasedBweV2::SeedBandwidthEstimate` (new) when the loss-based estimator is ready and the requested start bitrate is above its
  current result; the seed is capped at the configured maximum and clears HOLD, padding and the increase window. Upstream resets only
  the delay-based limit, so a loss-based HOLD at an old low rate wins on the next feedback and blocks probing (tgcalls raises the start
  bitrate when a camera turns on after audio-only). No change at call start (the estimator has no observations yet) and none for a
  lower or equal start bitrate. A lossy link can overshoot once until the next observations pull the estimate down.

### Mac build without the obsoleted screen and window capturers (2026-12-19, 1987226)
- What: the Mac CMake source list drops `mac/screen_capturer_mac.mm`, `desktop_frame_cgimage.mm`, `desktop_frame_provider.mm`, `desktop_frame_utils.cc`, `screen_capturer_darwin.mm` and `window_capturer_mac.mm`. `nanogram/mac/desktop_capture_stubs.mm` defines `DesktopCapturer::CreateRawScreenCapturer` (ScreenCaptureKit capturer only when a caller allows it) and `CreateRawWindowCapturer` (null). `desktop_frame_iosurface.mm` and `screen_capturer_sck.mm` stay. Upstream source files are not edited.
- Why: those files call `CGDisplayStream*`, `CGWindowListCreateImage*` and `CGDisplayCreateImage`, obsoleted in macOS 15; without them the Mac build can use the app's macOS 26 target instead of a literal 14.0.
- Where: `CMakeLists.txt`, `nanogram/build-files/mac-cmake.txt`, `nanogram/BUILD-FILES.md`, `nanogram/mac/desktop_capture_stubs.mm`, test `nanogram/test_mac_no_legacy_capture.py`.
- Upstream: no (Nanogram's callers use ScreenCaptureKit through tgcalls).
- Sync: after an upstream import regenerate the Mac list with the script in BUILD-FILES.md, keep the six files out and the stubs in; run `nanogram/test_mac_no_legacy_capture.py`.

### Opus DRED computed on demand (2026-12-28)
- What: `AudioEncoderOpusConfig::dred_on_demand`, `WebRtcOpus_SetDredOnDemand`; the encoder sets it when `dred_duration > 0`.
- Where: `api/audio_codecs/opus/audio_encoder_opus_config.h`, `modules/audio_coding/codecs/opus/opus_interface.{h,cc}`,
  `audio_encoder_opus.cc`.
- Upstream: no. Needs `OPUS_SET_DRED_ON_DEMAND` of klaipher/opus (guarded by `#ifdef`).
- Sync: re-apply the field and the call next to the DRED duration setup.

### A quieter probe controller (2026-12-29)
- What: "Not sending probe in bandwidth limited state" is logged at `LS_VERBOSE` instead of `LS_INFO`.
- Why: during a limited call it repeats many times a second and fills the app's call log.
- Where: `modules/congestion_controller/goog_cc/probe_controller.cc`.
- Upstream: no. Sync: re-apply the level.

### Software video decoders: picture size and threads
- What: `api/video/video_codec_constants.h` (`kMaxDecodedPictureAreaPixels`), `vp9_frame_buffer_pool.h/.cc` and its test,
  `libvpx_vp8_decoder.cc`, `libvpx_vp9_decoder.cc`, `dav1d_decoder.cc`; every place is marked `// Nanogram:`.
- Why: the other side of a call chooses the picture size, and upstream's limits (16384x16384) are far above what a call
  sends; a second thread costs more energy than it saves time for small pictures on Apple cores. Android keeps upstream's threads.
- Drop when: upstream lowers the limits; the thread part when a device measurement says otherwise.

### No deprecated calls in the compiled sources (2026-12-30)
- What: `CopyOnWriteBuffer::AppendData`/`SetData` call sites use `Append`/`Set` (media/sctp, modules/rtp_rtcp,
  modules/video_coding, pc); `network_types.cc` and `audio_device_defines.h` silence one use each, with the reason.
- Why: Nanogram builds this tree with deprecations as errors.
- Upstream: upstream WebRTC moves the same calls over time; take upstream's side on conflict.

- `call/receive_stream.h`: `ReceiveStreamRtpConfig::local_ssrc` is removed. Upstream keeps it, deprecated and unused, for
  code outside its tree; nothing in the apps reads it.
- `api/audio_options.{h,cc}`, `media/engine/webrtc_voice_engine.cc`: `AudioOptions::ios_force_software_aec_HACK` is
  removed (deprecated upstream, never set by tgcalls); echo cancellation on iOS stays the one of the system.
