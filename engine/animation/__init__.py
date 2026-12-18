from math import cos, pi, sin

import numpy as np

from ..characters import pose
from ..core import V, ease, lerp, rot, up


def steps(phase, at, heading=None, contact=1.0):
    # A foot stays on a single tread until the other foot has landed.
    feet = []
    for d in (-1, 1):
        offset = (d + 1) // 2
        n = 2 * int(np.floor((phase - offset) / 2)) + offset
        w = ease(contact, 2, phase - n)
        a, b = at(n, d), at(n + 2, d)
        pitch = () if heading is None else (rot(lerp(heading(n), heading(n + 2), w)),)
        feet.append(
            (
                lerp(a, b, w) + up * ((0.28 if contact == 1 else 0.54) * sin(w * pi)),
                n if phase - n <= contact else None,
                *pitch,
            )
        )
    return feet


def turn(t, start, end, yaw0, yaw1):
    return lerp(yaw0, yaw1, ease(start, end, t))


def gesture(t, start, end):
    return sin(pi * ease(start, end, t))


def walk(m, t, spec, origin, yaw=0, stride=0.85, cadence=2.3, running=False, wave=0, **pose_args):
    phase = t * cadence
    A = rot(yaw)

    def at(j, d):
        return origin + A @ V(0.17 * d, 0, (j + 0.5) * stride)

    feet = steps(phase, at, contact=0.69 if running else 1.0)
    o = origin + A[:, 2] * phase * stride
    swing = cos(phase * pi)
    hands = [
        o + A @ V(0.476 * d, 1.52 + 0.22 * running + 0.13 * swing**2, 0.12 + d * swing * 0.48)
        for d in (-1, 1)
    ]
    hands[1] = lerp(hands[1], o + A @ V(0.75 + 0.14 * sin(t * 16), 2.71, 0.32), wave)
    return pose(
        m,
        t,
        spec,
        o,
        yaw,
        feet=feet,
        hands=hands,
        bob=(0.14 if running else 0.07) * sin(phase * pi) ** 2,
        lean=0.16 if running else 0.043,
        bank=0.054 * swing,
        **pose_args,
    )


def arrival(a, b, t0, stride=0.62, cadence=2.6):
    """The time a stroll from a to b started at t0 is standing still again."""
    n = max(1, int(np.ceil(np.linalg.norm(np.asarray(b, float) - np.asarray(a, float)) / stride)))
    return t0 + (n + 2) / cadence


def stroll(m, t, spec, a, b, t0, end_yaw=None, stride=0.62, cadence=2.6, running=False, hold=None, **pose_args):
    """Walk from ground point `a` to `b`, starting at time t0, then stop and stand facing `end_yaw`.

    Before t0 the character stands at `a` facing the walk; after arriving it stands at `b` with the same feet
    a plain pose(..., b, yaw=end_yaw) uses, so a later pose() call continues without a pop. Feet are planted
    treads (no slide). `hold=(side_index, world_pos)` keeps one hand on a prop while the other swings."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    dist = float(np.linalg.norm(d))
    walk_yaw = float(np.arctan2(d[0], d[2])) if dist > 1e-6 else (end_yaw or 0.0)
    if end_yaw is None:
        end_yaw = walk_yaw
    end_yaw = walk_yaw + (end_yaw - walk_yaw + pi) % (2 * pi) - pi
    n = max(1, int(np.ceil(dist / stride)))
    s = dist / n
    u = d / dist if dist > 1e-6 else np.zeros(3)
    phase = float(np.clip((t - t0) * cadence, 0.0, n + 2.0))

    def heading(j):
        return end_yaw if j >= n else walk_yaw

    def at(j, side):
        if j >= n:
            return b + rot(end_yaw) @ V(0.194 * side, 0, 0.056 * side)
        return a + u * float(np.clip(j * s, 0, dist)) + rot(walk_yaw) @ V(0.17 * side, 0, 0)

    feet = steps(phase, at, heading=heading, contact=0.69 if running else 1.0)
    o = a + u * float(np.clip((phase - 0.5) * s, 0, dist))
    yaw = lerp(walk_yaw, end_yaw, ease(n, n + 2, phase))
    A = rot(yaw)
    mv = float(np.clip(min(phase, n + 2 - phase), 0, 1))
    swing = cos(phase * pi) * mv
    hands = [
        o + A @ V(0.476 * side, 1.52 + 0.22 * running * mv + 0.13 * swing**2, 0.12 + side * swing * 0.48)
        for side in (-1, 1)
    ]
    if hold is not None:
        hands[hold[0]] = hold[1](o, A) if callable(hold[1]) else hold[1]
    m.held = hands
    return pose(
        m,
        t,
        spec,
        o,
        yaw,
        feet=feet,
        hands=hands,
        bob=(0.14 if running else 0.07) * sin(phase * pi) ** 2 * mv,
        lean=pose_args.pop("lean", 0.0) + (0.16 if running else 0.043) * mv,
        bank=0.054 * swing,
        **pose_args,
    )


def hands_for(kind, o, yaw, target=None, t=0.0):
    """Two world hand positions (side -1, +1) for a named gesture of a character standing at o facing yaw.

    chin: thinking, right hand under the chin · hips: both fists on the hips · shrug: both hands out, palms up ·
    point: right arm points at `target` · wave: right hand waves overhead. Blend with lerp and an envelope."""
    A = rot(yaw)
    o = np.asarray(o, float)
    if kind == "chin":
        return (None, o + A @ V(0.1, 2.42, 0.62))
    if kind == "hips":
        return (o + A @ V(-0.5, 1.5, 0.08), o + A @ V(0.5, 1.5, 0.08))
    if kind == "shrug":
        return (o + A @ V(-0.78, 2.05, 0.4), o + A @ V(0.78, 2.05, 0.4))
    if kind == "wave":
        return (None, o + A @ V(0.7 + 0.15 * sin(t * 14), 3.15, 0.35))
    if kind == "point":
        sh = o + A @ V(0.42, 2.35, 0.15)
        aim = np.asarray(target, float) - sh if target is not None else A @ V(0.3, 0.2, 1.0)
        return (None, sh + aim / max(np.linalg.norm(aim), 1e-6) * 0.85)
    raise ValueError(f"unknown gesture {kind}")
