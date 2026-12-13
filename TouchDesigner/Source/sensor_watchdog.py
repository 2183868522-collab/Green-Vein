"""Read-only link health: mark stale input without forcing the tree to zero."""
import time

last_status_check = 0.0


def onFrameStart(frame):
    global last_status_check
    status = parent().op('sensor_status')
    now = time.monotonic()
    if now - last_status_check < 0.2:
        return
    last_status_check = now
    status['port', 1] = str(parent().op('serial1').par.port.eval())
    receiver = parent().op('sensor_receive_callbacks').module
    last_valid = receiver.last_valid_time
    for key, count in (('valid_packets', receiver.valid_count),
                       ('invalid_packets', receiver.invalid_count)):
        if status[key, 1].val != str(count):
            status[key, 1] = str(count)
    if last_valid is None:
        state, age = 'WAITING', '-'
    else:
        elapsed = max(0.0, now - last_valid)
        state = 'LIVE' if elapsed <= 1.0 else 'STALE'
        age = format(elapsed, '.2f')
    if status['state', 1].val != state:
        status['state', 1] = state
    status['age_seconds', 1] = age
    return
