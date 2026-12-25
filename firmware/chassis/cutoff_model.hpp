#pragma once
#include "interlock.hpp"

namespace ax {
// 下一版硬件互锁的事件模型。独立监测信号默认无效，不能由 MCU 许可位代替。
struct Monitors {
    bool logic_ok{}, battery_ok{}, present{}, watchdog_ok{}, feedback_valid{};
    bool boost_ok{}, upper_ok{}, stop_n{}, driver_ok{}, off_dock{}, battery_only{};
};
struct Gates {
    bool boost{}, upper{}, motor{};
};

class CutoffModel {
    bool power_reset=false, motor_reset=false;
    bool boost_seen=false, upper_seen=false;
    Gates out{};
public:
    /// 在监测信号或请求变化时评估。主控停更时，外部监测事件仍须能独立撤销许可。
    Gates event(const Monitors& m, const Outputs& request) {
        const bool healthy=m.logic_ok && m.battery_ok && m.present && m.watchdog_ok &&
            m.feedback_valid && !request.charge;
        // 上身故障锁存。先观察到请求和有效反馈均撤销，再按升压、接通的顺序启动。
        if (!healthy || !request.boost || (out.upper && !request.upper) ||
            (request.upper && (!out.boost || !m.boost_ok)) ||
            (boost_seen && !m.boost_ok) || (m.upper_ok && !out.upper) || (upper_seen && !m.upper_ok)) {
            power_reset=healthy && !request.boost && !request.upper && !request.motor &&
                !m.boost_ok && !m.upper_ok;
            boost_seen=upper_seen=motor_reset=false;
            out={};
            return out;
        }
        out.boost=out.boost || (power_reset && !request.upper && !request.motor && !m.boost_ok);
        power_reset=false;
        out.upper=out.boost && request.upper;
        boost_seen=out.boost && m.boost_ok;
        upper_seen=out.upper && m.upper_ok;
        // 不用 STOP_IN 阻止上身冷启动。电机单独锁存，停机信号解除不能恢复旧动作。
        const bool ready=out.upper && m.upper_ok && m.stop_n && m.driver_ok &&
            m.off_dock && m.battery_only;
        out.motor=ready && request.motor && (motor_reset || out.motor);
        motor_reset=ready && !request.motor;
        return out;
    }
};
}
