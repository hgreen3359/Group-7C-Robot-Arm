import pygame
import time
import generate_trajectories
import move



def connect_controller():
    pygame.init()
    pygame.joystick.init()

    count = pygame.joystick.get_count()
    print("Controllers detected:", count)

    if count == 0:
        raise SystemExit(
            "No controller detected. Connect your controller and try again."
        )

    pad = pygame.joystick.Joystick(0)
    pad.init()

    print("Controller connected successfully!")
    print("Controller name:", pad.get_name())
    print("Number of axes:", pad.get_numaxes())
    print("Number of buttons:", pad.get_numbuttons())
    print("Number of hats:", pad.get_numhats())

    return pad

JOINTS = ["base", "shoulder", "elbow", "wrist_pitch", "wrist_roll"]

def remote_control(pad, ser, LIMITS, current, pos, pitch, grip):
    STEP = 0.4
    height = 10 
    twist = 0
    current_twist = 0
    try:
        while True:
            pygame.event.pump()

            dx, dy = pad.get_hat(0)
            left_stick_click = pad.get_button(0)
            right_stick_click = pad.get_button(1)
            twist_clockwise = pad.get_button(8)
            twist_antclockwise = pad.get_button(9)
            # Update wrist pitch
            
            new_pitch = pitch

            if pad.get_button(0):
                new_pitch += STEP+0.5

            if pad.get_button(1):
                new_pitch -= STEP+0.5

            up = pad.get_button(2)
            down = pad.get_button(3)
           # Update wrist pitch
            new_height = height 

            if pad.get_button(2):
                new_height += STEP

            if pad.get_button(3):
                new_height -= STEP

            if twist_clockwise:
                current_twist += STEP+1 

            if twist_antclockwise:
                current_twist -= STEP+1

            twist_pulse = round(
                1500 + generate_trajectories.SIGN[4] *
                (current_twist - generate_trajectories.ZERO[4]) *
                generate_trajectories.US_PER_DEG
            )

            current = move.move_to(
                ser, LIMITS, "wrist_roll", twist_pulse, current
            )


            # Update XYZ position
            new_pos = [
                pos[0] + dy * STEP,
                pos[1] + dx * STEP,
                pos[2] + (new_height - height) * STEP
            ]

            # Only calculate IK if something changed
            if dx or dy or left_stick_click or right_stick_click or new_pitch != pitch or new_height != height:

                angles = generate_trajectories.ik(
                    new_pos[0],
                    new_pos[1],
                    new_pos[2],
                    new_pitch
                )

                if angles is not None:
                    pulses = generate_trajectories.angles_to_pulses(angles)

                    for joint, p in zip(JOINTS, pulses):
                        current = move.move_to(
                            ser, LIMITS, joint, p, current
                        )

                    pos = new_pos
                    pitch = new_pitch

            time.sleep(0.02)

    finally:
        ser.close()

