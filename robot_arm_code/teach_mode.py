import pygame
import time
import generate_trajectories
import move



def connect_controller():
    pygame.init()
    pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        raise SystemExit("No controller found")
    pad = pygame.joystick.Joystick(0)
    pad.init()
    print("Connected:", pad.get_name())
    return pad



JOINTS = ["base", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]

def remote_control(pad, ser, LIMITS, current, pos):
    # pos = [x, y, z] of the gripper right now (same units as your IK)
    STEP = 0.2   # grid units per loop while held

    try:
        while True:
            pygame.event.pump()
            dx, dy = pad.get_hat(0)

            if dx or dy:
                new_pos = [pos[0] + dy * STEP,    # up/down  -> x (forward/back)
                           pos[1] + dx * STEP,    # left/right -> y
                           pos[2]]

                angles = generate_trajectories.ik(new_pos[0], new_pos[1], new_pos[2], -90)

                if angles is not None:            # None means out of reach
                    pulses = generate_trajectories.angles_to_pulses(angles)
                    for joint, p in zip(JOINTS, pulses):
                        current = move.move_to(ser, LIMITS, joint, p, current)
                    pos = new_pos                 # only accept the move if it worked

            time.sleep(0.02)
    finally:
        ser.close()
