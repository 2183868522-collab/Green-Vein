"""TouchDesigner Serial DAT callbacks for tree_aduino.ino (9600, 8N1).

Keep the last complete valid sample.
This source is not a substitute for an active TouchDesigner/Arduino connection.
"""
import math
import time

# Module state starts fresh on project load; monotonic timestamps must not be
# restored from a saved TOE after a system reboot.
last_valid_time = None
valid_count = 0
invalid_count = 0


def parse_sample(message):
    """Return three finite 0..100 values, or None for headers/empty lines."""
    if isinstance(message, (bytes, bytearray)):
        message = message.decode('ascii', errors='strict')
    text = message.strip().lstrip('\ufeff')
    if not text or text.lower() == 'light1,light2,light3':
        return None
    fields = text.split(',')
    if len(fields) != 3:
        raise ValueError('expected exactly three comma-separated values')
    values = tuple(float(field.strip()) for field in fields)
    if any(not math.isfinite(v) or v < 0.0 or v > 100.0 for v in values):
        raise ValueError('sensor value must be finite and within 0..100')
    return values


def onReceive(dat, rowIndex, message, byteData):
    global last_valid_time, valid_count, invalid_count
    status = dat.parent().op('sensor_status')
    try:
        values = parse_sample(message)
    except (ValueError, UnicodeError):
        invalid_count += 1
        status['invalid_packets', 1] = str(invalid_count)
        return
    if values is None:
        return
    latest = dat.parent().op('sensor_latest')
    for column, value in enumerate(values):
        latest[1, column] = format(value, '.1f')
    # Mutating the receiving Serial DAT's storage inside its own callback can
    # invalidate its cook. Keep session counters in this callback module.
    valid_count += 1
    last_valid_time = time.monotonic()
    status['state', 1] = 'LIVE'
    status['valid_packets', 1] = str(valid_count)
    status['last_values', 1] = ','.join(format(v, '.1f') for v in values)
    return
