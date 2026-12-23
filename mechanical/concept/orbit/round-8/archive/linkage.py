"""早期四杆方案的侧视运动学，复数的实部朝前、虚部向上。旧轴距和载荷不适用于捧脸式。"""

import numpy as np

A = 9 + 26j
D = 19 + 25j
E0 = -5 + 15j
F0 = 15 + 13j


# 取两圆交点中与收臂状态同一支的解；保持EF相对前臂的固定偏角。
def pose(t):
    E = A + (E0 - A) * np.exp(1j * np.radians(t))
    s = D - E
    L = abs(s)
    b = abs(F0 - E0)
    d = abs(D - F0)
    q = (L * L + b * b - d * d) / (2 * L)
    h = np.sqrt(b * b - q * q)
    F = E + s / L * (q - 1j * h)
    unit = (F - E) / (F0 - E0)
    P = E + unit * (42 - 4j)
    return E, F, unit, P


if __name__ == "__main__":
    t = np.linspace(0, 95, 951)
    E, F, U, P = pose(t)

    def info(z):
        print("bounds:", z.real.min(), z.real.max(), z.imag.min(), z.imag.max())

    for n in (E, F, P, E + (54 - 4j) * U, E + (54 + 4j) * U):
        info(n)
    for n in (0, 10, 25, 40, 55, 65, 75, 80, 85, 90, 95):
        e, f, u, p = pose(n)
        print(n, np.round([e, f, p, np.degrees(np.angle(u)), e + 54 * u], 2))
    print(
        "Transmission angle min",
        np.degrees(np.arcsin(np.min(abs(((F - D) / (F - E) * abs(F - E) / abs(F - D)).imag)))),
    )
    print(
        "arm to fixed pivot gap",
        np.min(abs((D - A) / (E - A) - np.clip(((D - A) / (E - A)).real, 0, 1)) * abs(E - A)),
    )
    print("min link clearance vs head", 36 - (F.imag.max() + 3))
    # 肩臂4g 被动摇杆3g，前臂5g，掌6g，按各重心势能差分，单位kgf·cm。
    mc = 4 * (A + E) / 2 + 3 * (D + F) / 2 + 5 * (E + 16 * U) + 6 * (E + 42 * U)
    tau = np.gradient(mc.imag, np.radians(t)) / 10000
    print("static torque", np.max(abs(tau)), "pad slope x,z per rad", np.gradient(P, np.radians(t))[-1])
    print("maxlever", abs(np.gradient(P, np.radians(t))).max())
