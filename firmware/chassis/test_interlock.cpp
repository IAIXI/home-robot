#include <initializer_list>
#include "cutoff_model.hpp"
#include <cassert>
#include <cstdio>
using namespace ax;
struct Rig {
    Inputs i{};
    Interlock ctl{};
    Rig(ms t=0) {
        i.supply=Supply::battery;
        i.now=t; i.mv=3700; i.floor_clear=15; i.duration=1000;
        i.feedback_valid=i.logic_ok=i.present=i.stop_n=i.driver_ok=i.front_clear=i.rear_clear=true;
        i.standstill=i.current_zero=i.dock_known=true;
        assert(!step().motor);
    }
    Outputs step(ms dt=1) {
        i.now+=dt;
        i.source=i.battery=i.heartbeat=i.perception={true,i.now};
        return ctl.tick(i);
    }
    // 先采集一次合格电源，再单独请求充电。
    void begin_charge(Supply source=Supply::usb){
        i.supply=source;
        i.docked=source==Supply::dock;
        i.source_qualified=i.charge_budget=i.ntc_ok=true;
        assert(!step().charge);
        i.charge=true;
        assert(step().charge);
    }
    void ready(){
        i.power=true;auto a=step();assert(a.boost && !a.upper && !a.motor);
        i.boost_ok=true;auto b=step();assert(b.upper && !b.motor);
        i.upper_ok=true;assert(!step().armed);
    }
    void start(){
        ready(); i.arm=true;auto a=step(); assert(a.armed && !a.motor);
        i.move=true;assert(step().motor);
    }
};
// 用实际策略的输出驱动模型，再冻结 MCU 输出，只改变外部监测信号。
static void check_cutoff(){
    // 升压已就绪而上身尚未接通时掉压，即使 MCU 仍保持高请求也不能重新启机。
    {
        Monitors m{};
        m.logic_ok=m.battery_ok=m.present=m.watchdog_ok=m.feedback_valid=true;
        CutoffModel gate;
        Outputs req{};
        gate.event(m,req);
        req.boost=true;assert(gate.event(m,req).boost);
        m.boost_ok=true;assert(gate.event(m,req).boost);
        m.boost_ok=false;assert(!gate.event(m,req).boost);
        m.boost_ok=true;req.upper=true;assert(!gate.event(m,req).upper);
    }
    for(auto input:{&Monitors::logic_ok,&Monitors::battery_ok,&Monitors::present,
                    &Monitors::watchdog_ok,&Monitors::feedback_valid,&Monitors::boost_ok,
                    &Monitors::upper_ok,&Monitors::stop_n,&Monitors::driver_ok,
                    &Monitors::off_dock,&Monitors::battery_only}){
        Rig r;
        CutoffModel gate;
        Monitors m{};
        m.logic_ok=m.battery_ok=m.present=m.watchdog_ok=m.feedback_valid=true;
        m.driver_ok=m.off_dock=m.battery_only=true;
        assert(!gate.event(m,r.step()).boost);
        r.i.power=true;assert(gate.event(m,r.step()).boost);
        m.boost_ok=r.i.boost_ok=true;assert(gate.event(m,r.step()).upper);
        m.upper_ok=r.i.upper_ok=true;assert(!gate.event(m,r.step()).motor);
        m.stop_n=r.i.arm=true;assert(!gate.event(m,r.step()).motor);
        r.i.move=true;const auto frozen=r.step();assert(gate.event(m,frozen).motor);

        m.*input=false;
        const auto fault=gate.event(m,frozen);
        assert(!fault.motor);
        m.*input=true;
        const auto restored=gate.event(m,frozen);
        assert(!restored.motor);
        if(input==&Monitors::stop_n || input==&Monitors::driver_ok ||
           input==&Monitors::off_dock || input==&Monitors::battery_only){
            assert(fault.upper && restored.upper);
            Outputs idle=frozen;idle.motor=false;
            assert(!gate.event(m,idle).motor);assert(gate.event(m,frozen).motor);
        } else {
            assert(!fault.boost && !fault.upper && !restored.boost && !restored.upper);
            m.boost_ok=m.upper_ok=false;
            assert(!gate.event(m,frozen).boost);
            assert(!gate.event(m,{}).boost);
            Outputs restart{};restart.boost=true;
            assert(gate.event(m,restart).boost);
        }
    }
}
int main(){
    check_cutoff();
    puts("PASS cutoff model: 11 independent monitor faults with frozen MCU requests");
    for(auto input:{&Inputs::stop_n,&Inputs::driver_ok,&Inputs::feedback_valid,&Inputs::present,&Inputs::logic_ok,
                    &Inputs::boost_ok,&Inputs::upper_ok,&Inputs::front_clear,&Inputs::rear_clear,
                    &Inputs::power,&Inputs::dock_known,&Inputs::arm,&Inputs::move,
                    &Inputs::stop,&Inputs::docked,&Inputs::charge}){
        Rig r;r.start();r.i.*input=!(r.i.*input);assert(!r.step().motor);
        r.i.*input=!(r.i.*input);assert(!r.step().motor);
    }
    for(unsigned bit=1;bit<16;bit<<=1){
        Rig r;r.start();r.i.floor_clear^=bit;assert(!r.step().motor);
        r.i.floor_clear=15;assert(!r.step().motor);r.i.arm=r.i.move=false;r.step();
        r.i.arm=true;assert(r.step().armed);r.i.move=true;assert(r.step().motor);
    }
    for(auto input:{&Inputs::source,&Inputs::perception,&Inputs::heartbeat,&Inputs::battery}){
        Rig r;r.start();const ms n=input==&Inputs::heartbeat?300:input==&Inputs::perception?50:100;
        (r.i.*input).at=r.i.now-n+1;assert(r.ctl.tick(r.i).motor);
        --(r.i.*input).at;assert(!r.ctl.tick(r.i).motor);assert(!r.step().motor);
        Rig q;q.start();++(q.i.*input).at;assert(!q.ctl.tick(q.i).motor);
    }
    {Rig r(0xfffffff0u);r.i.duration=40;r.start();assert(r.step(39).motor);assert(!r.step().motor);assert(!r.step().motor);}
    {Rig r;r.start();assert(!r.step(50).boost);assert(!r.step().motor);}
    {Rig r;r.start();r.i.mv=3499;assert(!r.step().servo_permit);r.i.mv=3700;assert(!r.step().servo_permit);r.i.mv=3399;assert(!r.step().motor);r.i.mv=3700;assert(!r.step().motor);}
    {Rig r;r.i.mv=3399;r.i.home_only=true;r.start();r.i.mv=3299;assert(!r.step().boost);r.i.mv=3700;assert(!r.step().boost);}
    {Rig r;r.i.arm=r.i.move=true;r.ready();assert(!r.step().motor);}
    {Rig r;r.i.power=true;assert(r.step().boost);for(int j=0;j<49;j++)assert(r.step(10).boost);assert(!r.step(10).boost);r.i.boost_ok=true;assert(!r.step().upper);}
    for(auto n:{0u,10001u}){Rig r;r.ready();r.i.arm=true;r.step();r.i.duration=n;r.i.move=true;assert(!r.step().motor);}
    for(auto input:{&Inputs::source_qualified,&Inputs::feedback_valid,&Inputs::charge_budget,
                    &Inputs::ntc_ok,&Inputs::standstill,&Inputs::current_zero}){
        Rig r;r.begin_charge();
        assert(r.step().charge);r.i.*input=false;assert(!r.step().charge);r.i.*input=true;
        assert(!r.step().charge);r.i.charge=false;r.step();r.i.charge=true;assert(r.step().charge);
    }
    for(auto source:{Supply::unknown,Supply::dual,Supply::usb,Supply::dock}){
        Rig r;r.start();r.i.supply=source;assert(!r.step().motor);
        r.i.supply=Supply::battery;assert(!r.step().motor);
    }
    // 切换期间即使能力标志保持真，也不继承上一电源的许可。
    for(auto from:{Supply::usb,Supply::dock}){
        for(auto to:{Supply::unknown,Supply::battery,Supply::dual,Supply::usb,Supply::dock}){
            if(from==to)continue;
            Rig r;r.begin_charge(from);r.i.supply=to;r.i.docked=to==Supply::dock;
            assert(!r.step().charge);assert(!r.step().charge);
            r.i.charge=false;r.step();r.i.charge=true;
            assert(r.step().charge==(to==Supply::usb || to==Supply::dock));
        }
        Rig r;r.begin_charge(from);r.i.source.at-=100;
        assert(!r.ctl.tick(r.i).charge);assert(!r.step().charge);
    }
    for(auto input:{&Inputs::docked,&Inputs::dock_known}){
        Rig r;r.begin_charge(Supply::dock);r.i.*input=false;
        assert(!r.step().charge);r.i.*input=true;assert(!r.step().charge);
    }
    {Rig r;r.begin_charge();r.i.charge=false;r.step();r.i.supply=Supply::dock;
     r.i.docked=r.i.charge=true;assert(!r.step().charge);assert(!r.step().charge);}
    puts("PASS chassis policy: faults, restarts, freshness, timing, rollover, power and charge");
}
