# Generated Android JNI glue (M159)

The jni_zero output for the Android Java of this tree, taken unchanged from Telegram-Android 13.4.0 (DrKLO/Telegram
378037ad, which builds the same WebRTC, f52456fd65, with the same Java): Telegram generates it with its
`TMessagesProj/jni/voip/tools/gen_webrtc_jni.sh` (Chromium's `third_party/jni_zero` at the `chromium_revision` of
`DEPS`; per-file headers, no multiplexing, no hashed names), and commits it.

- `sdk/android/generated_*_jni/X_jni.h` (+ `X_shared_jni.h`) and `rtc_base/base_java_jni/Logging_jni.h` (186 headers,
  from Telegram's `TMessagesProj/jni/voip/webrtc_jni_generated`). Use this directory as an include root next to the
  repository root.
- `java/`: the `@NativeMethods` proxies (`org/webrtc/**/XJni.java`, `org/jni_zero/{CommonApisJni,JniZeroJni}.java`),
  `org/jni_zero/GEN_JNI.java` (every Java->native method; native symbols are `Java_org_jni_1zero_GEN_1JNI_*`) and the
  three `java_cpp_enum` outputs `Priority`, `NetworkPreference`, `VideoFrameBufferType` (from Telegram's
  `TMessagesProj_Modules/webrtc`). Gradle adds `java/` as a source directory next to `sdk/android/api`,
  `sdk/android/src/java`, `rtc_base/java/src` and `third_party/jni_zero/java/src`.

The jni_zero runtime it pairs with is `third_party/jni_zero` (C++ and `java/src/org/jni_zero`, Telegram-Android 13.4's
copy of Chromium's jni_zero at M159). Regenerate when a Java file with `@CalledByNative`/`@NativeMethods` changes
(Telegram's four crash guards in the Android Java change no native method). Not carried: the instrumentation-test and
native-unittest headers, and `experiments/registered_field_trials.h` (the Android CMake generates it from
`experiments/field_trials.py`).
