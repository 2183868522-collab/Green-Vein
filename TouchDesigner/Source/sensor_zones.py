"""Execute DAT Frame Start callbacks for R4's three light-responsive zones.

Keep this DAT with the state Table DAT in the controller Base. The level1–3
and phase1–3 rows drive the shaders. The strength1–3, source, stage and signal
rows are optional monitor values. The live receiver keeps its R3 interface.
"""

import math
import time


_ZONES = ('trunk', 'stem', 'leaf')
_LEVEL_ATTACK = (0.30, 0.24, 0.20)
_GROWTH = (3.50, 3.00, 2.50)
_RELEASE = (4.00, 3.60, 3.20)
_AMBIENT_DEAD_ZONE = 0.035
_MIN_CALIBRATION_SPAN = 2.0
_ZERO = (0.0, 0.0, 0.0)

_demo_stages = [('standby', 0.65, _ZERO)]
for _zone_index, _zone in enumerate(_ZONES):
    for _strength, _duration in ((0.20, 1.45), (0.55, 1.55), (1.0, 2.00)):
        _targets = tuple(_strength if index == _zone_index else 0.0 for index in range(3))
        _demo_stages.append((_zone, _duration, _targets))
    _demo_stages.append(('standby', _RELEASE[_zone_index] + 0.15, _ZERO))
_DEMO_DURATION = sum(duration for _, duration, _ in _demo_stages)

_ROOT_WAVE_SECONDS = 2.1
_root_wave_lit = False
_root_wave_started = None

_last_frame_time = None
_demo_started = None
_level = [0.0, 0.0, 0.0]
_phase = [0.0, 0.0, 0.0]


def _clamp01(value):
    return max(0.0, min(1.0, value)) if math.isfinite(value) else 0.0


def _manual_targets(control):
    return tuple(_clamp01(float(getattr(control.par, f'Demo{index}').eval()))
                 for index in range(1, 4))


def _analog_strength(raw, ambient, bright):
    if not 0.0 <= ambient <= 100.0 or not 0.0 <= bright <= 100.0:
        return None
    span = bright - ambient
    if abs(span) < _MIN_CALIBRATION_SPAN:
        return None
    normalized = (raw - ambient) / span
    return _clamp01((normalized - _AMBIENT_DEAD_ZONE) / (1.0 - _AMBIENT_DEAD_ZONE))


def _read_packets(now):
    project = op('/project1')
    if project is None:
        return None, 'WAITING'
    latest = project.op('sensor_latest')
    status = project.op('sensor_status')
    if latest is None or status is None:
        return None, 'WAITING'

    state = status['state', 1]
    if state is None or state.val != 'LIVE':
        return None, state.val if state is not None else 'WAITING'

    # The table may contain its saved LIVE label before the watchdog cooks.
    receiver = project.op('sensor_receive_callbacks')
    if receiver is not None:
        last_packet = getattr(receiver.module, 'last_valid_time', None)
        if last_packet is None:
            return None, 'WAITING'
        if now - last_packet > 1.0:
            return None, 'STALE'

    try:
        values = tuple(float(latest[1, index].val) for index in range(3))
    except (AttributeError, TypeError, ValueError):
        return None, 'INVALID'
    if any(not 0.0 <= value <= 100.0 for value in values):
        return None, 'INVALID'
    return values, 'LIVE'


def _live_targets(control, now):
    values, signal = _read_packets(now)
    if values is None:
        return _ZERO, signal

    input_mode = getattr(control.par, 'Inputmode', None)
    if input_mode is not None and str(input_mode.eval()).lower() == 'analog':
        strengths = []
        invalid_channels = []
        for index, raw in enumerate(values, start=1):
            ambient = float(getattr(control.par, f'Ambient{index}').eval())
            bright = float(getattr(control.par, f'Bright{index}').eval())
            strength = _analog_strength(raw, ambient, bright)
            if strength is None:
                invalid_channels.append(str(index))
                strength = 0.0
            strengths.append(strength)
        if invalid_channels:
            signal = 'CALIBRATE ' + ','.join(invalid_channels)
        return tuple(strengths), signal

    strengths = []
    for index, raw in enumerate(values, start=1):
        flipped = bool(getattr(control.par, f'Invert{index}').eval())
        digital = 100.0 - raw if flipped else raw
        strengths.append(float(digital > 50.0))
    return tuple(strengths), signal


def _demo_targets(elapsed):
    cycle_time = elapsed % _DEMO_DURATION
    for stage, duration, targets in _demo_stages:
        if cycle_time < duration:
            return targets, stage
        cycle_time -= duration
    return _ZERO, 'standby'


def _active_stage(targets):
    active = [name for name, strength in zip(_ZONES, targets) if strength > 0.0]
    return ' + '.join(active) if active else 'standby'


def _approach(current, target, dt, rise, fall):
    if current < target:
        return min(target, current + dt / rise)
    return max(target, current - dt / fall)


def _advance_zone(index, strength, dt):
    # A fast but low-amplitude first response makes weak light readable.
    # Growth remains independently limited to the reached intensity band.
    level_target = 0.90 * strength + 0.10 * math.sqrt(strength)
    phase_target = 0.14 + 0.86 * strength if strength > 0.0 else 0.0
    _level[index] = _approach(_level[index], level_target, dt,
                              _LEVEL_ATTACK[index], _RELEASE[index])
    _phase[index] = _approach(_phase[index], phase_target, dt,
                              _GROWTH[index], _RELEASE[index])


def _set_if_changed(table, key, value):
    cell = table[key, 1]
    if cell is not None and cell.val != value:
        table[key, 1] = value


def _root_wave_age(strength, now):
    global _root_wave_lit, _root_wave_started
    # Hysteresis keeps small analog changes from repeatedly starting a pulse.
    if strength <= 0.035:
        _root_wave_lit = False
    elif strength >= 0.08 and not _root_wave_lit:
        _root_wave_lit = True
        _root_wave_started = now
    if _root_wave_started is None:
        return _ROOT_WAVE_SECONDS
    return min(_ROOT_WAVE_SECONDS, now - _root_wave_started)


def onFrameStart(frame):
    global _last_frame_time, _demo_started
    now = time.monotonic()
    dt = max(0.0, now - _last_frame_time) if _last_frame_time is not None else 0.0
    _last_frame_time = now

    control = parent()
    table = control.op('state')
    if table is None:
        return
    source = str(control.par.Source.eval()).lower()
    if source == 'demo' and control.par.Demoplay.eval():
        if _demo_started is None:
            _demo_started = now
        strengths, stage = _demo_targets(now - _demo_started)
        signal = 'PLAYBACK'
    else:
        _demo_started = None
        if source == 'live':
            strengths, signal = _live_targets(control, now)
        else:
            strengths, signal = _manual_targets(control), 'MANUAL'
        stage = _active_stage(strengths)

    for index, strength in enumerate(strengths):
        _advance_zone(index, strength, dt)
        _set_if_changed(table, f'level{index + 1}', f'{_level[index]:.5f}')
        _set_if_changed(table, f'phase{index + 1}', f'{_phase[index]:.5f}')
        _set_if_changed(table, f'strength{index + 1}', f'{strength:.5f}')
    root_channel = int(str(control.par.Rootinput.eval())[-1]) - 1
    _set_if_changed(table, 'rootwaveage', f'{_root_wave_age(strengths[root_channel], now):.4f}')
    _set_if_changed(table, 'source', source)
    _set_if_changed(table, 'stage', stage)
    _set_if_changed(table, 'signal', signal)
