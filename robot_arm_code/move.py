import time

# Channel numbers: check these against your arm's wiring
CH = {"base": 0, "shoulder": 1, "elbow": 2, "wrist_pitch": 3, "wrist_roll": 4, "gripper": 5}
current = [1500, 1500, 1500, 1500, 1500]  # pulses (us) at start-up

def move_to(ser, limits, joint, pos, current, t=5):
    lo, hi = limits[joint]
    pos = max(lo, min(hi, pos))          # clamp to the safe range
    ser.write(f"#{CH[joint]} P{pos} T{t}\r".encode())
    time.sleep(t / 1000)  
    match joint:

        case "base":
            current[0] = pos
        case "shoulder":
            current[1] = pos
        case "elbow":
            current[2] = pos
        case "wrist_pitch":
            current[3] = pos
        case "wrist_roll":
            current[4] = pos


    return current
        




def gripper_activate(ser, limits,  open_close):
    hi, lo = limits["gripper"]

    if open_close == "open":
        move_to(ser, limits, "gripper", hi, current)

    elif open_close == "close":
        move_to(ser, limits, "gripper", lo, current)

    return current


def home_position(ser, limits ): # home position for the robot
    current = [1500, 1500, 1500, 1500, 1500]  
    move_to(ser, limits, "base", 1500, current)
    move_to(ser, limits, "shoulder", 1500, current)
    move_to(ser, limits, "elbow", 1500, current)
    move_to(ser, limits, "wrist_pitch", 1500, current)
    # move_to(ser, limits, "wrist_roll", 1500, current   )
    gripper_activate(ser, limits,  open_close="open")
    print("Testing wrist servo")

    move_to(ser, limits, "wrist_pitch", 1200, current)
    time.sleep(2)

    move_to(ser, limits, "wrist_pitch", 1800, current)
    time.sleep(2)

    move_to(ser, limits, "wrist_pitch", 1500, current)
    time.sleep(2)

    return current

def send_trajectory(current, trajectory, ser, LIMITS):

    for frame in trajectory:
        current = move_to(ser, LIMITS, "base", frame[0], current=current)
        current = move_to(ser, LIMITS, "shoulder", frame[1], current=current)
        current = move_to(ser, LIMITS, "elbow", frame[2], current=current)
        current = move_to(ser, LIMITS, "wrist_pitch", frame[3], current=current)

        current=move_to(ser,LIMITS,"wrist_pitch",frame[3],current=current)
        # current = move_to(ser, LIMITS, "wrist_roll", frame[0], current=current)


    return current
