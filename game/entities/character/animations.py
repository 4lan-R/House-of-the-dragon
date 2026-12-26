import itertools

# Seconds, shoulder pitch/yaw, blade pitch/yaw/roll in character space.
SWING = (
    (0, 0, 0, 16, 0, 25),
    (0.105, -58, 55, 40, 78, 8),
    (0.19, -88, -12, 74, -14, 0),
    (0.285, -62, -46, 108, -68, 0),
    (0.44, 0, 0, 16, 0, 25),
)


# The same contact interval drives animation, trail sampling and damage.
CUTS = (
    SWING,
    (
        SWING[0],
        (0.105, -70, -54, 104, -84, -14),
        (0.19, -93, -14, 81, -16, 0),
        (0.285, -54, 58, 53, 78, 18),
        SWING[-1],
    ),
    (
        SWING[0],
        (0.105, -157, -12, -18, -14, 0),
        (0.19, -106, -15, 69, -13, 0),
        (0.285, -52, -18, 136, -20, 0),
        SWING[-1],
    ),
)


def swing_pose(t, cut=0):
    for start, end in itertools.pairwise(CUTS[cut]):
        if t <= end[0]:
            u = (t - start[0]) / (end[0] - start[0])
            # Ease into the cut and out of the follow-through.
            if start[0] == 0 or end == SWING[-1]:
                u = u * u * (3 - 2 * u)
            return tuple(a + (b - a) * u for a, b in zip(start[1:], end[1:]))
    return SWING[-1][1:]


def sword_pose(body, sword, t: float, cut=0):
    lift, turn, pitch, yaw, roll = swing_pose(t, cut)
    body.right_arm.rotation = (lift, turn, 0)
    sword.position = body.right_hand.get_position(body)
    sword.rotation = (pitch, yaw, roll)


def shield_pose(body, shield, t: float):
    body.left_arm.rotation = (-85 * t, 30 * t, 0)
    shield.position = (-0.56 + 0.45 * t, 0.76 + 0.24 * t, 0.10 + 0.46 * t)
    shield.rotation = (0, -54 * (1 - t), 0)


def archer_pose(npc, cooldown):
    npc.bow.rotation_x = max(0, npc.delay - (cooldown - 0.3)) * 65
