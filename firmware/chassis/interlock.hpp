#pragma once
#include <cstdint>

// AX-C01 policy model. No GPIO, timers, interrupts, motor control or charge detection.
namespace ax {
using ms = std::uint32_t;
struct Sample {
    bool valid{};
    ms at{};
    bool fresh(ms now, ms limit) const { return valid && ms(now-at)<limit; }
};
struct Inputs {
    ms now{};
    Sample battery{}, heartbeat{}, perception{}, source{};
    unsigned mv{};
    bool logic_ok{}, present{}, boost_ok{}, upper_ok{}, stop_n{}, driver_ok{};
    bool front_clear{}, rear_clear{}, docked{}, dock_known{}, external_power{};
    unsigned floor_clear{}; // Bits FL, FR, RL, RR. Unknown or stale = not clear.
    bool source_qualified{}, ntc_ok{}, charge_budget{}, current_zero{}, standstill{};
    bool power{}, arm{}, move{}, home_only{}, charge{}, stop{};
    ms duration{};
};
struct Outputs {
    bool boost{}, upper{}, motor{}, charge{}, armed{}, servo_permit{}, return_only{};
};
class Interlock {
    enum class Stage { off, boost, upper, ready };
    Stage stage=Stage::off;
    bool initialized=false, prev_p=false, prev_a=false, prev_m=false, prev_c=false;
    bool servo_armed=false, armed=false, moving=false, homing=false, charging=false;
    ms prior{}, entered{}, started{}, duration{};
public:
    Outputs tick(const Inputs& i) {
        const bool tick_ok=initialized && ms(i.now-prior)<50;
        const bool p=tick_ok && i.power && !prev_p;
        const bool a=tick_ok && i.arm && !prev_a;
        const bool m=tick_ok && i.move && !prev_m;
        const bool c=tick_ok && i.charge && !prev_c;
        prior=i.now; initialized=true;
        prev_p=i.power; prev_a=i.arm; prev_m=i.move; prev_c=i.charge;
        const bool battery=i.battery.fresh(i.now,100) && i.mv>=3300 && i.mv<=4200;
        const bool supply=tick_ok && i.logic_ok && battery && i.present && i.power && !i.charge;
        if (!supply) stage=Stage::off;
        else switch(stage) {
            case Stage::off:
                if (p && !i.upper_ok && !i.boost_ok) {stage=Stage::boost; entered=i.now;}
                break;
            case Stage::boost:
                if (ms(i.now-entered)>=500 || i.upper_ok) stage=Stage::off;
                else if (i.boost_ok) {stage=Stage::upper; entered=i.now;}
                break;
            case Stage::upper:
                if (ms(i.now-entered)>=500 || !i.boost_ok) stage=Stage::off;
                else if (i.upper_ok) stage=Stage::ready;
                break;
            case Stage::ready:
                if (!i.upper_ok || !i.boost_ok) stage=Stage::off;
                break;
        }
        const bool safe=stage==Stage::ready && i.stop_n && !i.stop && i.driver_ok &&
            i.heartbeat.fresh(i.now,300) && i.perception.fresh(i.now,50) &&
            i.floor_clear==15 && i.front_clear && i.rear_clear && i.dock_known &&
            !i.docked && i.source.fresh(i.now,100) && !i.external_power && !i.charge;
        const bool low=i.mv<3400;
        if (!safe || !i.arm || (moving && (ms(i.now-started)>=duration ||
            !i.move || (low && !homing) || homing!=i.home_only))) {
            armed=moving=false;
        } else if (a && !i.move && i.standstill) {
            armed=true; servo_armed=i.mv>=3500;
        } else if (m && armed) {
            if (i.duration>0 && i.duration<=10000 && (!low || i.home_only) && i.standstill) {
                moving=true; homing=i.home_only; duration=i.duration; started=i.now;
            } else armed=false;
        }
        if (!armed || i.mv<3500) servo_armed=false;
        // Bench profile: no concurrent upper power or motion, qualified source required.
        const bool allow=tick_ok && i.logic_ok && i.source.fresh(i.now,100) &&
            i.external_power && i.source_qualified && i.ntc_ok && i.charge_budget &&
            i.standstill && i.current_zero && i.charge && !i.arm && !i.move &&
            !i.power && !i.upper_ok && !i.boost_ok && !i.stop && battery;
        charging=allow && (charging || c);
        return {stage!=Stage::off,stage==Stage::upper || stage==Stage::ready,
                moving,charging,armed,safe && servo_armed,low};
    }
};
}
