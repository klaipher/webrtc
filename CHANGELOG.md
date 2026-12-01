# webrtc (Nanogram fork) changelog

Branch `nanogram` (alias `nanogram-security-fixes`), the WebRTC tree built by Nanogram for iOS, macOS and Android. Base: `telegram-m159` (ali-fareed/webrtc, Telegram-iOS 13.5) since the 13.5 sync; `M123` before.

Newest first. Fork-only commits, grouped by day; entries for new work go on top under `## Unreleased`, then are
moved under their date when the app repositories pin them.

## Unreleased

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

