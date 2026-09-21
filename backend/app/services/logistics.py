"""物流轨迹模拟：发货后按时间推进节点，演示用（1 分钟推进一站，约 6 分钟到签收）。

真实快递接口需要企业资质与授权 key，本地体验版刻意不发外网请求。
"""

import random
from datetime import datetime, timedelta

COMPANY = "顺丰速运"
STEP_SECONDS = 60

NODES = [
    ("已揽收", "茶叶已小心装箱，{city}茶山营业部快递员已揽收"),
    ("运输中", "快件已从{city}发出，正穿越山水奔赴下一站"),
    ("到达分拨中心", "快件已抵达{city}中转场，茶香完好、包裹无损"),
    ("到达目的地城市", "快件已到达{to_city}，正在分拣"),
    ("派送中", "{courier}（{phone}）正在为您派件，请保持电话畅通"),
    ("已签收", "快件已签收，感谢与一叶春秋共饮此杯。签收人：家人代收"),
]


def make_tracking_no() -> str:
    return "SF" + "".join(random.choices("0123456789", k=12))


def _courier(i: int) -> dict:
    names = ["陈驿站", "李小哥", "王茶使", "赵快腿"]
    return {"courier": names[i % len(names)],
            "phone": "138****" + f"{(i * 7919) % 10000:04d}"}


def timeline(ship_time: datetime, from_city: str, to_city: str) -> list[dict]:
    """按发货时刻生成全程节点；当前时刻已过几步就展示几步（末步为签收）。"""
    elapsed = (datetime.now() - ship_time).total_seconds()
    steps = min(len(NODES), int(elapsed // STEP_SECONDS) + 1)
    out = []
    for i in range(steps):
        t = ship_time + timedelta(seconds=i * STEP_SECONDS)
        fmt = {"city": from_city, "to_city": to_city, **_courier(i)}
        out.append({"seq": i + 1, "time": t.strftime("%m-%d %H:%M"),
                    "status": NODES[i][0], "desc": NODES[i][1].format(**fmt)})
    out.reverse()  # 最新在前
    return out


def is_signed(ship_time: datetime) -> bool:
    return (datetime.now() - ship_time).total_seconds() >= len(NODES) * STEP_SECONDS
