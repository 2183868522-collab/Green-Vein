"""Embedded in Green Vein - OSC.toe as /project1/osc_callbacks, an OSC In DAT callback."""
import math
import time

last_packet = None


def onReceiveOSC(dat, rowIndex, message, bytes, timeStamp, address, args, peer):
    global last_packet
    if peer is None or peer.address not in ('127.0.0.1', '::1', '::ffff:127.0.0.1'):
        return
    control = dat.parent().op('r2_visual_control')
    if address == '/cgv/light' and len(args) == 3:
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= 1 for v in args):
            return
        for index, value in enumerate(args, start=1):
            p = getattr(control.par, 'Demo' + str(index))
            if abs(p.eval() - value) > 0.000001:
                p.val = value
        if control.par.Demoplay.eval():
            control.par.Demoplay = False
    elif address == '/cgv/auto' and len(args) == 1 and args[0] == 1:
        if not control.par.Demoplay.eval():
            control.par.Demoplay = True
    else:
        return
    last_packet = time.monotonic()
