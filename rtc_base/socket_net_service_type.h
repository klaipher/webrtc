#ifndef RTC_BASE_SOCKET_NET_SERVICE_TYPE_H_
#define RTC_BASE_SOCKET_NET_SERVICE_TYPE_H_

#include <atomic>

namespace webrtc {

// NANOGRAM PATCH: Call Traffic Priority. The NET_SERVICE_TYPE_* value (<sys/socket.h>) that every socket made by
// PhysicalSocket::Create asks for (SO_NET_SERVICE_TYPE); 0, the default, asks for nothing. Process-wide, set by
// tgcalls' CallsRuntimeSwitches. Header only, so no build list gains a source file. Only Apple builds read it.
inline std::atomic<int>& SocketNetServiceTypeValue() {
  static std::atomic<int> value{0};
  return value;
}

inline void SetSocketNetServiceType(int value) {
  SocketNetServiceTypeValue().store(value, std::memory_order_relaxed);
}

inline int SocketNetServiceType() {
  return SocketNetServiceTypeValue().load(std::memory_order_relaxed);
}

}  // namespace webrtc

#endif  // RTC_BASE_SOCKET_NET_SERVICE_TYPE_H_
