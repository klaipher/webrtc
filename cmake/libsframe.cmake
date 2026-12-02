# Cisco's SFrame library (third_party/sframe/src, cisco/sframe 6a37f061, the M159 DEPS pin) with Chromium's
# namespace.h (third_party/sframe), configured as Chromium's third_party/sframe/BUILD.gn and the iOS Bazel build do:
# BoringSSL crypto (-DBORINGSSL, the headers of TG_OWT_OPENSSL_INCLUDE_PATH), namespace `sframe`. WebRTC's
# modules/sframe includes "third_party/sframe/src/include/sframe/sframe.h" from the repository root; the library
# headers include <sframe/...> and <namespace.h>, hence the two public include roots.
add_library(libsframe OBJECT EXCLUDE_FROM_ALL)
init_target(libsframe)
add_library(tg_owt::libsframe ALIAS libsframe)

link_openssl(libsframe)

set(libsframe_loc ${third_party_loc}/sframe/src)

nice_target_sources(libsframe ${libsframe_loc}
PRIVATE
    src/crypto.cpp
    src/crypto.h
    src/crypto_boringssl.cpp
    src/header.cpp
    src/header.h
    src/result.cpp
    src/sframe.cpp
    include/sframe/map.h
    include/sframe/result.h
    include/sframe/sframe.h
    include/sframe/span.h
    include/sframe/vector.h
)

target_compile_definitions(libsframe PRIVATE BORINGSSL)

target_include_directories(libsframe
PUBLIC
    $<BUILD_INTERFACE:${third_party_loc}/sframe>
    $<BUILD_INTERFACE:${libsframe_loc}/include>
    $<INSTALL_INTERFACE:${webrtc_includedir}/third_party/sframe>
    $<INSTALL_INTERFACE:${webrtc_includedir}/third_party/sframe/src/include>
)
