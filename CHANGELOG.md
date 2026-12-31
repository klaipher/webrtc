# webrtc (Nanogram fork) changelog

Branch `nanogram` (alias `nanogram-security-fixes`), the WebRTC tree built by Nanogram for iOS, macOS and Android. Base: `telegram-m159` (ali-fareed/webrtc, Telegram-iOS 13.5) since the 13.5 sync; `M123` before.

Newest first. Fork-only commits, grouped by day; entries for new work go on top under `## Unreleased`, then are
moved under their date when the app repositories pin them.

## Unreleased

- 2026-12-31 (`4bafb53`): The macOS WebRTC archive merge omits the empty Mach-O members emitted for
  inactive source files. Preserve the order, bytes and symbols of the remaining members.

- 2026-12-31 (`e3e561f`): Annotate the audio device name and GUID output arrays with their existing
  null handling. Clang checks these parameters in both playback and recording enumeration.

- 2026-12-31: Complete the pointer contracts checked by Apple Clang in WebRTC headers. Use the existing Abseil nullability annotations (`76f244d`, `a3c4c0b`, `e70985b`, `5758820`, `3acb9b9`, `c457a68`, `7396e9f`, `d6f2822`, `1ba1018`, `c3cefd3`).

- 2026-12-31 (8224d3b6d) The iOS Metal renderer coalesces frame notifications on the main queue and keeps the timed render loop paused.

- 2026-12-31 (r1230): `slCreateEngine` carries a local pragma: OpenSL ES is deprecated as a whole since API level 30, and
  `opensles_common.cc` is its backend. Android only.
- 2026-12-30 (r1230): no deprecated call is left that the apps compile, so their exception for this tree can go:
  `CopyOnWriteBuffer::Append`/`Set` instead of `AppendData`/`SetData` (same bytes), and two local pragmas where the
  deprecated member or overload has to stay (`network_types.cc`, `audio_device_defines.h`). The unused
  `ReceiveStreamRtpConfig::local_ssrc` is removed: every copy of the settings counted as a use of it.
  So is `AudioOptions::ios_force_software_aec_HACK`, which nothing set.
- 2026-12-30 (r1230): the software decoders of a call take pictures of up to 4096x4096 by area
  (`kMaxDecodedPictureAreaPixels`): VP9 through the size of the buffers its pool hands out, VP8 by the size in a key frame
  before libvpx sees it, AV1 through `frame_size_limit`. A 5120x2880 screen still fits.
- 2026-12-30 (r1230), iOS and macOS: VP9 and AV1 up to 1280x720 are decoded on one thread (25 to 45% and about 27% fewer
  cycles on an M4 than with two or more). `Dav1dDecoder` reads the size from the sequence header of a key frame and opens
  the decoder again when it crosses that line, so a larger picture gets all threads.
- 2026-12-29 (r1230): "Not sending probe in bandwidth limited state" is logged at `LS_VERBOSE`; it filled the call log.
- 2026-12-28, Opus DRED on demand (r1230): `AudioEncoderOpusConfig::dred_on_demand` (false by default) sets the opus
  fork's `OPUS_SET_DRED_ON_DEMAND` through the new `WebRtcOpus_SetDredOnDemand` when DRED is on. Compiled out against a
  libopus without that CTL. tgcalls sets the field for 1:1 calls, so pin both together.
- 2026-12-26, Android simulcast in group calls (Telegram-Android 13.4.6, 4a0740dc): `HardwareVideoEncoder.encodeTextureBuffer`
  makes its own EGL surface current for every frame, marked `// Telegram:`. tgcalls' `SimulcastEncoderAdapter` runs one hardware
  encoder per layer on the same thread; without it only the encoder initialised last stayed bound, so the other layers swapped an
  unbound surface and sent no frames. Java only: iOS and macOS compile nothing new.
- 2026-12-19, Mac build without the obsoleted capturers (r1219, 1987226): the Mac CMake list no longer names
  `mac/screen_capturer_mac.mm`, `desktop_frame_cgimage.mm`, `desktop_frame_provider.mm`, `desktop_frame_utils.cc`,
  `screen_capturer_darwin.mm` and `window_capturer_mac.mm` (they use `CGDisplayStream*`, `CGWindowListCreateImage*` and
  `CGDisplayCreateImage`, obsoleted in macOS 15, so the library could not build for macOS 26). New
  `nanogram/mac/desktop_capture_stubs.mm` defines `DesktopCapturer::CreateRawScreenCapturer` (a ScreenCaptureKit capturer only
  when the caller allows it) and `CreateRawWindowCapturer` (null); `desktop_frame_iosurface.mm` and `screen_capturer_sck.mm`
  stay. `nanogram/build-files/mac-cmake.txt` regenerated (1,425 to 1,420 entries), `nanogram/BUILD-FILES.md` updated, Python
  guard `nanogram/test_mac_no_legacy_capture.py`. Upstream sources are untouched; iOS and Android lists unchanged. Pairs with
  tgcalls 1bb43c8 (ScreenCaptureKit picker).
- A raised start bitrate now also restarts the loss-based BWE v2 estimate (CALL-02, 2026-12-15): `SendSideBandwidthEstimation::SetBitrates` calls the new `LossBasedBweV2::SeedBandwidthEstimate` when the client start bitrate is above the loss-based result and the estimator already has observations; the seed clears HOLD, padding and the increase window. Before, only the delay-based limit was reset, a loss-based HOLD at the audio-only rate (79 kbps) overrode the raise on the next feedback and `ProbeController` refused to probe while loss-limited, so a camera started after audio-only dropped 720p to 180p for about 44 s. Test: `LossBasedBweV2Test.SeedRestartsEstimateFromRaisedStartBitrate`.
- abseil as Telegram-iOS 13.5 ships it (owner rule 2026-12-07: always take upstream; its vendored abseil has `ABSL_OPTION_HARDENED 1` and `ABSL_OPTION_USE_STD_SOURCE_LOCATION 0`): `third_party/abseil-cpp` moves from the official `abseil/abseil-cpp` d9b93ccc to klaipher/abseil-cpp branch `nanogram` e1105dd0 (d9b93ccc + a416010e HARDENED 1 + 542527d7 USE_STD_SOURCE_LOCATION 0 + the fork's record files; `options.h` is blob-identical to Telegram-iOS 13.5's and to Telegram for macOS 13.4.0's tg_owt 33fb26b6 `deps/abseil-cpp`; Telegram-Android 13.4.4 builds pristine abseil with hardening off, so only Android differs from its upstream), `.gitmodules` url and `branch = nanogram` updated; the comments in `cmake/libabsl.cmake`, `nanogram/BUILD-FILES.md` and `nanogram/apply_abseil_workaround.sh` now name the fork. Out-of-bounds access on abseil spans, containers and iterators now aborts under `NDEBUG` in iOS, macOS and Android (std::optional and StatusOr are not covered). The build lists, defines and C++ standards are unchanged (no extra define is needed; nothing in this tree defines `ABSL_OPTION_*`). Push order: klaipher/abseil-cpp first, then this branch; in an existing app checkout run the app's setup twice after the pin moves, because the first `git submodule sync` runs before the new `.gitmodules` url is checked out.
- A video decoder factory can turn off the receive-side VP8 QP parse (port of Telegram's tg_owt `macos-m159` 6b8027bb, the API half of 21dfc1e2 from its M122 tree): new `virtual bool VideoDecoderFactory::ShouldParseReceiveQp() const`, true by default; `VideoReceiveStream2::OnEncodedFrame` runs `vp8::GetQp` only when the stream's decoder factory returns true, otherwise the frame is reported to `OnPreDecode` with QP -1. Lets the Mac's sandboxed call video decoder be the only code that parses remote VP8 bitstreams. No factory in this tree overrides it, and a factory that does not override it behaves as before (iOS and Android unchanged). Both files are blob-identical to tg_owt `macos-m159` after 6b8027bb (`video_decoder_factory.h` 6fba2eef, `video_receive_stream2.cc` 6ea9e313).
- macOS audio capture ignores an empty input buffer (port of Telegram's tg_owt `macos-m159` 5f2a66e2, Telegram for macOS 13.4.0, which carries be15cd19 from its M122 tree): `AudioDeviceMac::implInDeviceIOProc` returns 0 when the device hands it no buffer (`mNumberBuffers == 0`) or a buffer without data (`mData == NULL`), instead of copying `mDataByteSize` worth of samples from a missing or null buffer into the capture ring buffer (a crash in calls). The check runs after the stop and `_recording` checks, so stopping capture is unchanged. macOS only.
- libsrtp 448c27f9 (v2.8.2) -> 64e5ecf1 (cisco/libsrtp tag v2.8.3, 2026-12-04), `libsrtp_config/config.h` version strings 2.8.3. 2.8.3 adds one fix (#857, 9838277a): `srtp_unprotect_aead` returns `srtp_err_status_parse_err` for a packet that uses cryptex while RFC 6904 header-extension encryption is on, instead of walking header elements from a pointer that, after cryptex unprotect, addresses the last CSRC and is not bounded by the packet (an out-of-bounds read). The non-AEAD path already failed this way. No source file was added or removed, so the build lists are unchanged.
- NetEq holds playout while an asynchronous audio decoder starts or answers (TGCALLS PATCH: async decoder, port of
  Telegram's tg_owt `macos-m159` 02724cfc, ef87ba83 and 4538dd6c, which carry 371819cf and 0975ad15 from Telegram for macOS
  13.3.0). New `AudioDecoder::kTemporarilyUnavailable` (-3) and `kPayloadPending` (-4), reported by a decoder that decodes in
  another process (the Mac's CallsMediaHelper.xpc). NetEq then queues packets (200 packets / 1 MiB before playout started,
  the newest 50 after) and replays them from `GetAudio` (at most 1 ms per tick) with their arrival tick
  (`PacketArrivedInfo::arrival_ticks`, `PacketArrivalHistory::Insert/GetDelayMs`), keeps a pending playout for the next tick,
  plays held frames outside the output statistics, and conceals a decode still pending after playout started with its expand,
  without resetting the decoder. Three NANOGRAM PATCH deviations keep in-process decoders as before:
  `jitter_buffer_packets_received` counts a packet once on arrival (D1), only a replayed packet uses its receive time in the
  DRED stall check (D2), a first packet is reinitialised before the RED and payload-type checks (D3). No decoder in this tree
  returns the new codes, so iOS, Android and the Mac with audio isolation off are unchanged (the Mac's
  `packages/CallsMediaIsolation/tests/neteq_inert.sh` compiles the old and new NetEq and compares 7 scenarios).
  `NetEqImplTest.DecodingError` allows the extra `ErrorCode()` calls; the `DecisionLogic` tests mock `GetDelayMs(_, _)`.
- Opus DRED with the weights compiled into libopus (NANOGRAM PATCH): `WebRtcOpus_DnnWeightsBuiltIn()` (`opus_interface`)
  probes once whether libopus has DRED with built-in weights (a DRED decoder parses the TOC-only packet {0xF8}: 0 with
  built-in weights, OPUS_UNIMPLEMENTED otherwise). With built-in weights the encoder gives DRED to a positive
  `dred_duration_10ms` without a blob, and the decoder and `WebRtcOpus_DecoderEnableDred` skip the blob check and
  `OPUS_SET_DNN_BLOB` (such a libopus refuses it); a blob is ignored. The encoder log says `weights built in|from the blob`.
  For nanogram-deps OPUS_DRED=ON (all three apps). Telegram's blob path (USE_WEIGHTS_FILE) is kept.
- Opus encoder with a libopus built without DRED (OPUS_DRED=OFF, the shared options of iOS, macOS and Android): `AudioEncoderOpusImpl::RecreateEncoderInstance` asks for a DRED duration only when one is wanted and falls back to none when libopus refuses it. Telegram's DRED patch (f52456fd65) ran `RTC_CHECK_EQ(WebRtcOpus_SetDredDuration(inst_, d), 0)` unconditionally; a DRED-less libopus answers OPUS_UNIMPLEMENTED (-5) even for 0, so every Opus encoder, and with it every call, aborted (host crash reports of `group_opus_dred_unavailable_test`, which never asks for DRED). A freshly created encoder already has DRED off.
- Mac: optional dav1d AV1 decoder in `tg_owt` (branch `mac-m159-cmake`, not built), as Telegram for macOS 13.3's tg_owt has it: `TG_OWT_DAV1D_INCLUDE_PATH` (`cmake/external.cmake`; must hold `dav1d/dav1d.h`) compiles `modules/video_coding/codecs/av1/dav1d_decoder.cc`, and `cmake/nanogram_shims.cmake` exposes the headers at `third_party/dav1d/libdav1d/include` (M159's include path). The Mac's `CallsMediaHelper` decodes AV1 with `CreateDav1dDecoder()`; unset, nothing changes. `build-files/mac-cmake.txt` 1,425 sources.
- Mac CMake build on M159 (branch `mac-m159-cmake`, not built): the source lists in `CMakeLists.txt` and `cmake/libsdkmacos.cmake` follow the M159 tree (files moved, removed and added since M123, e.g. `api/webrtc_sdp.cc`, `api/video/*` from `media/base`, `video/timing/*`, `p2p/dtls/*`, `api/stats/*`, `rtc_base/{crypto_random,clock_aligner,log_sinks,network_monitor_factory}.cc`, `RTCNativeVideo{En,De}coder.mm`, `RTCDtlsFingerprint.mm`, `RTCRtpSource.mm`); every listed file exists in the tree (227 entries of the M123 lists did not), no new duplicates; the Mac list is 1,424 sources (was 1,464), a superset of the iOS M159 BUILD's except dav1d, the UIKit/iOS network-monitor and audio helpers, and two test/fuzzer files. New `cmake/libsframe.cmake`: Cisco's SFrame (`third_party/sframe/src` 6a37f061) as an OBJECT library linked into `tg_owt`, configured as the iOS Bazel `sframe` target (BoringSSL, Chromium's `namespace.h`). Defines: `WEBRTC_WITHOUT_RUST` (the C++ corruption-detection path, as iOS); `WEBRTC_USE_H264_DECODER` dropped (M159 has no such guard; the decoder follows `WEBRTC_USE_H264`, so behaviour is unchanged). `cmake/nanogram_shims.cmake` links `TG_OWT_LIBVPX_INCLUDE_PATH` at `third_party/libvpx/source/libvpx` (M159 includes libvpx by that path). The Linux-only Wayland stub inputs and the empty Apple removal block are gone. `nanogram/gen_build_lists.py` knows `${libsframe_loc}` and any loop variable in the iOS BUILD; `build-files/mac-cmake.txt` regenerated, `BUILD-FILES.md` counts updated. Not checked: `cmake/libabsl.cmake`'s abseil target list against M159's abseil use, and whether the lists are complete enough to link; the Mac build will show both.
- Android on M159 (Telegram-Android 13.4.0, 378037ad, which builds f52456fd65 too): the Android Java is M159's again (the 28 Telegram-modified M123-era `org.webrtc` files, the 9 Android-only files and the `EglThread.java` deletion are reverted to f52456fd65; Telegram moved its renderer and capturer changes into the app for M159) plus Telegram's four `// Telegram:` crash guards (`Camera2Session`, `SurfaceTextureHelper`, `YuvConverter`, `AndroidVideoDecoder`). `third_party/jni_zero` is Telegram-Android 13.4's copy of Chromium's M159 jni_zero (C++ and `java/src/org/jni_zero`; our M123 snapshot and its `<iterator>` include fix are gone, the new `jni_wrappers.h` includes `<iterator>` itself). `nanogram/android-generated` holds Telegram-Android 13.4's generated JNI headers (186) and generated Java (52: `*Jni.java`, `GEN_JNI.java`, `Priority`, `NetworkPreference`, `VideoFrameBufferType`). Removed because Telegram-Android keeps them in the app for M159 or dropped them: `modules/audio_device/android` (legacy ADM, now the app's `jni/voip/legacy_adm`), its `audio_device_impl.{cc,h}` wiring, `kAndroidScreenAudio`/`kAndroidMergedScreenAudio` in `api/audio/audio_device.h`, the JVM thread tracking and voiceengine class list in `modules/utility`, iSAC beyond M159's four pitch/VAD files, `common_types.h`. Those files are f52456fd65's again; iOS and macOS compile none of the removed code (the `audio_device_impl` and `jvm_android` hunks were `WEBRTC_ANDROID`-only). Not built.
- Merge Telegram's webrtc `telegram-m159` f52456fd65 (Telegram-iOS 13.5: WebRTC main a9a462f42 of 2026-11-09 plus Telegram's nine TGCALLS PATCH/SEAM commits, Opus DRED among them) into the fork on branch `sync-13.5`. Merged with 590a8b2 (the old M123 pin) as the merge base (`git merge-recursive 590a8b2 -- HEAD f52456fd65`), so Telegram's re-done or dropped M123 patches follow Telegram and only our 590a8b2..6107c2d delta is carried over. 62 conflicts, resolved file by file:
  - Taken from M159 (our change is upstream there or superseded): the `absl_nonnull` rewrite (23 files), eleven of the twelve tg_owt fixes (byte-identical or WebRTC's own version and tests; our duplicate tests that use removed APIs such as `FieldTrialBasedConfig` dropped), the debug-log drops, the include-hygiene and OpenSSL-accessor edits, the timer clamp in `audio_device_buffer.cc`, Android's H.265 parser bounds checks (WebRTC's H.265 parser replaced Telegram's), `pc/webrtc_sdp.cc` (moved to `api/`, fix included).
  - Kept and adapted: Opus decoder complexity (after Telegram's DRED setup, never below DRED's 5, read from the decoder's `FieldTrialsView` because M159 has no global field trials); macOS audio device (`std::span` instead of `rtc::ArrayView`, the new ring buffer); OpenH264 trace callback; Android legacy ADM wiring and the two screen-audio `AudioLayer` values (now in `api/audio/audio_device.h`); JVM thread tracking and the voiceengine class list; Metal renderer, ICE comparator, desktop differ, sequence checker, BWE `Config()`.
  - Android Java: the 28 Telegram-modified `org.webrtc` files are held whole at our versions (a hunk mix with M159's rewritten Egl/Network classes would not compile); `EglThread.java` stays deleted.
  - Checked with `clang++ -fsyntax-only -std=c++20` (macOS host, abseil d9b93ccc, libopus 1.6.1, OpenH264 and libyuv headers): `audio_decoder_opus.cc`, `opus_interface.cc`, `h264_encoder_impl.cc`, `audio_device_impl.cc` (with `WEBRTC_INCLUDE_INTERNAL_AUDIO_DEVICE`), `audio_device_mac.cc`, `RTCMTLRenderer.mm`, `sequence_checker_internal.cc`, `desktop_capturer_differ_wrapper.cc`, `basic_ice_controller.cc`, `net_test_helpers.cc`, `loss_based_bwe_v2.cc`: no errors. No build ran.
- Dependencies follow Telegram-iOS 13.5: abseil-cpp gitlink 2065f4de (LTS 20260817.0) -> d9b93ccc (Chromium's M159 roll, pristine; the lifetimebound fallback patch still applies); libsrtp a566a9cf (v2.5.0) -> 448c27f9 (v2.8.2; Telegram ships v2.8.0, 2.8.2 adds the RTP unprotect length check 3adaf11), `libsrtp_config/config.h` version strings 2.8.2; new `third_party/sframe/src` gitlink cisco/sframe 6a37f061 (M159's DEPS pin; the 13 files Telegram vendors are blob-identical to it) and `third_party/sframe/namespace.h` (Chromium's glue, blob 62ade099). crc32c stays 21fc8ef3 (Telegram did not move it).
- Records: NANOGRAM-CHANGES.md rewritten for the M159 base (sections for the dependency pins and the OpenH264 log; the tg_owt-fixes and tgcalls-seam sections are gone because M159 carries them); `nanogram/BUILD-FILES.md` marks the build-file lists and CMake source lists as M123 lists to regenerate before the Mac or Android pin moves; `cmake/libabsl.cmake` and `apply_abseil_workaround.sh` comments name the new abseil.

## 2026-12-01 (pinned by Nanogram iOS 13.2)

- Opus decoder complexity from `WebRTC-Audio-OpusGeneratePlc/Enabled,complexity:N/` (`AudioDecoderOpusImpl`, new `WebRtcOpus_DecoderSetComplexity`), so the concealment NetEq asks for can be libopus's deep PLC (N >= 5). tgcalls sets complexity 5 for 1:1 calls (owner-approved 2026-12-01). Absent or 0: unchanged.
- jni_zero/scoped_java_ref.h includes <iterator> (std::input_iterator_tag did not compile on its own with the NDK 30 libc++; found by the syntax-only check of the carried third_party files).
- macOS CMake builds `rtc_base/boringssl_certificate.cc` and `boringssl_identity.cc` (the iOS and Android lists already had them). The Mac moves from OpenSSL to the shared BoringSSL headers (`TG_OWT_OPENSSL_INCLUDE_PATH`); with BoringSSL `ssl_identity.cc`, `ssl_certificate.cc` and `openssl_stream_adapter.cc` use `BoringSSLIdentity` and `BoringSSLCertificate`, so without these two files the Mac link fails. `nanogram/build-files/mac-cmake.txt` regenerated (1,462 to 1,464 sources). Not built. `build-files/common-all-three.txt` is regenerated (1,113 to 1,115 files compiled by all three; the platform-only counts are unchanged).
- Records: libyuv is named as klaipher/libyuv `nanogram` 947f5326 (upstream 0b8dd231 minus the Bazel files), not 'the official 0b8dd231'; the behaviour-jump list now names the Mac items (reflector ports under 1024, TGCALLS seams, H.264 decoder gate, FFmpeg 7+ pts fix).
- third_party/libevent removed (84 files): Android moved to the stdlib task queue, iOS and the Mac never compiled libevent. The three build-file lists were regenerated from the integrated app build files (mac 1,462, Android 1,343, iOS 1,288, common 1,113) and BUILD-FILES.md updated.
- CMake abseil: libabsl is an INTERFACE target over abseil's STATIC archives, which a static `libtg_owt.a` does not absorb (tg_owt had them as an OBJECT library inside it); the Mac ships only that archive. On Apple platforms `cmake/libabsl.cmake` now collects the transitive abseil archives and merges them into `libtg_owt.a` after the build (`libtool -static`, option `TG_OWT_MERGE_ABSEIL`, default ON). Check `nm -u` on the final archive.
- Android Java: `sdk/android/api/org/webrtc/EglThread.java` removed (and its `sdk/android/BUILD.gn` entry). It needs `EglBase.EglConnection`, which the Telegram-modified `EglBase.java` folded in with the Android Java does not have, and the Android app never compiled it. The srcDirs class set is now exactly Android's 173 files (checked both ways with `comm -3`).
- CMake libyuv list: the MSA header and sources are gone from `cmake/libyuv.cmake` (and its remove block). The single libyuv (klaipher/libyuv 947f5326) no longer has them, and CMake stops at configure on a missing source file. All 71 remaining paths exist in 947f5326.
- One source for iOS, macOS and Android: debug-log hunks dropped; abseil LTS 20260817.0 (`absl_nonnull`/`absl_nullable`); libsrtp v2.5.0, crc32c 21fc8ef3, usrsctp removed; pffft, rnnoise, libevent, jni_zero under `third_party/`; macOS audio device, Metal renderer, OpenSSL accessors, include hygiene, ICE comparator fix; Android legacy audio device, iSAC, JVM thread tracking, H.265 bounds checks, Java and generated JNI headers; the CMake build at the repository root with include shims. Details in NANOGRAM-CHANGES.md.
- Merge Telegram's webrtc 590a8b2 ("Check vector sizes when crossfading from CNG/expand to normal", CVE-2026-9119) into the fork. Its `normal.cc` and `normal.h` are byte-identical to our 0ee3826 (verified with `git diff` of both blobs), so the code stays as is; `normal_unittest.cc` takes upstream's version (our 0ee3826 test edit of `LastModeRfc3389CngSmallInput` is replaced). Merged, not rebased: the pin moves forward without a force-push, and 590a8b2 is now an ancestor, so the next upstream sync starts from it. The other 11 fork fixes are untouched (`git diff` 86cd593..merge touches only `normal_unittest.cc`).

## 2026-11-04

- Check desktop capture bounds during resolution changes (2c6b83a)
- Clamp NetEq crossfades to the available audio samples (0ee3826)
- Reject wrapped packet sequences beyond the FEC mask (2623f0b)
- Avoid integer overflow in UniqueTimestampCounter (fdb34df)
- Limit remote simulcast layers to the codec capacity (96d5e31)
- Reject SCTP acknowledgments beyond sent data (82a3e8b)
- Clear channels before removing stopped transceivers (2627100)
- Fix VP8 temporal layer bounds checking (0d3db3a)
- Route OpenH264 encoder messages to the WebRTC log (69cd34d)
- Fix possible use-after-free on GOOG_DELTA_ACK (7a953a0)
- Fix possible crash on DTLS/SCTP in unsupported media (f0cb1f3)
- Fix possible crash on zero-length GOOG_MISC_INFO (095a245)

## 2026-09-19

- tgcalls seam: RTCConfiguration::disable_payload_type_demuxing (6513c71)

