#include <initializer_list>
#include "interlock.hpp"
#include <cassert>
#include <cstdio>
using namespace ax;
struct Rig {
    Inputs i{};
    Interlock ctl{};
    Rig(ms t=0) {
        i.now=t; i.mv=3700; i.floor_clear=15; i.duration=1000;
        i.logic_ok=i.present=i.stop_n=i.driver_ok=i.front_clear=i.rear_clear=true;
        i.standstill=i.current_zero=i.dock_known=true;
        assert(!step().motor);
    }
    Outputs step(ms dt=1) {
        i.now+=dt;
        i.source=i.battery=i.heartbeat=i.perception={true,i.now};
        return ctl.tick(i);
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
int main(){
    for(auto input:{&Inputs::stop_n,&Inputs::driver_ok,&Inputs::present,&Inputs::logic_ok,
                    &Inputs::boost_ok,&Inputs::upper_ok,&Inputs::front_clear,&Inputs::rear_clear,
                    &Inputs::power,&Inputs::dock_known,&Inputs::arm,&Inputs::move,
                    &Inputs::stop,&Inputs::external_power,&Inputs::docked,&Inputs::charge}){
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
    for(auto input:{&Inputs::source_qualified,&Inputs::external_power,&Inputs::charge_budget,
                    &Inputs::ntc_ok,&Inputs::standstill,&Inputs::current_zero}){
        Rig r;r.i.external_power=r.i.source_qualified=r.i.charge_budget=r.i.ntc_ok=r.i.charge=true;
        assert(r.step().charge);r.i.*input=false;assert(!r.step().charge);r.i.*input=true;
        assert(!r.step().charge);r.i.charge=false;r.step();r.i.charge=true;assert(r.step().charge);
    }
    puts("PASS chassis policy: faults, restarts, freshness, timing, rollover, power and charge");
}
