"""复核熊掌的正投影活动范围，不包含轴向干涉和磁力。只依赖 Python 标准库。"""

from math import cos, radians, sin


def inner_edge(x, radius, degrees):
    """以 14 × 18 mm 矩形包络单掌，返回靠胸部中线一侧的横坐标。"""
    angle = radians(degrees)
    tilt = radians(108 - degrees)
    return x + radius * cos(angle) - 7 * abs(cos(tilt)) - 9 * abs(sin(tilt))


def minimum(x, radius):
    """逐侧求最小距离。左右镜像时即使错时，两侧也都不会越过各自的内界。"""
    angles = (216 - i / 10 for i in range(961))
    return min((inner_edge(x, radius, a), a) for a in angles)


if __name__ == "__main__":
    for name, x, radius in [("原 B", 36, 20), ("调整 B", 38, 19)]:
        distance, angle = minimum(x, radius)
        print(
            f"{name}　角度 {angle:.1f}°　净距 {2 * distance:.2f} mm　居中放入 12 mm 竹笋后每侧 {distance - 6:.2f} mm"
        )
