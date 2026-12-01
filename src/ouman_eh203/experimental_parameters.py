"""Registry-driven scalar experiments on isolated physical controllers.

No production authorization, no raw-byte editor and no assumption that a
matching layout proves field semantics. Curve coordinates/modes have their
own editor because of their interdependent representation.
"""
from decimal import Decimal
from .registry import FIELDS
from .metadata import PARAMETERS
from .backup import READ_LENGTHS, firmware_version, inspection_profile

MAP = {key: tuple(field) for key,*field in FIELDS if '_curve_' not in key}
KEYS = tuple(MAP)


def limits(key):
    """Wire-representable limits; manual limits are advisory in test mode."""
    if key not in MAP:
        return None
    _, _, width, signed, factor, _ = MAP[key]
    bits = 8*width
    low = -(1 << (bits-1)) if signed else 0
    high = (1 << (bits-int(signed)))-1
    return Decimal(low)*Decimal(factor), Decimal(high)*Decimal(factor)


def available_values(state):
    result = {}
    for key, (pid, offset, width, signed, factor, _) in MAP.items():
        data = state.get(pid, b'')
        if len(data) == READ_LENGTHS.get(pid) and offset+width <= len(data):
            result[key] = Decimal(int.from_bytes(data[offset:offset+width],
                                                   'big', signed=signed))*Decimal(factor)
    return result


def values_from_capture(snapshot):
    from .bench_parameter import _partial_state
    _, state, _ = _partial_state(snapshot)
    return available_values(state)


def warnings_for(changes, *, fi=False):
    warnings = []
    for key, _, new in changes:
        meta = PARAMETERS[key]
        name = meta['label']['fi' if fi else 'en'] or key
        manual = meta.get('manual_range')
        choices = meta.get('choices')
        if manual and not Decimal(str(manual[0])) <= new <= Decimal(str(manual[1])):
            warnings.append(name + (': ohjekirjan alueen ulkopuolella' if fi else ': outside manual range')
                            + f' ({manual[0]}…{manual[1]})')
        elif not manual and not choices:
            warnings.append(name + (': ohjekirjan arvorajaa ei tunneta' if fi else ': manual limits unknown'))
        if choices and new not in choices:
            warnings.append(name + (': tuntematon valintakoodi' if fi else ': unverified choice code'))
        if meta.get('dependencies'):
            warnings.append(name + (': tarkista asetuksen riippuvuudet LCD:ltä' if fi else ': check dependencies on LCD'))
    return warnings


# Observed mirror destinations; only predict them, never transmit a second
# write to the mirror. Missing mirrors in older layouts are not required.
MIRRORS = {
    'l1_parallel_shift': (65, 9),
    'l2_parallel_shift': (66, 9),
    'room_delay': (14, 16),
    'signal_min': (14, 11),
    'signal_max': (14, 12),
}


def plan(snapshot, values):
    from .bench_parameter import Draft, _partial_state
    identity, state, layout = _partial_state(snapshot)
    available = available_values(state)
    if set(values) - set(available):
        raise ValueError('Unknown field or candidate ID/length mismatch')
    patches = {}
    changes = []
    for key, old in available.items():
        if key not in values:
            continue
        new = Decimal(str(values[key]))
        lo, hi = limits(key)
        if not new.is_finite() or not lo <= new <= hi:
            raise ValueError('Outside wire representation: ' + key)
        pid, offset, width, signed, factor, _ = MAP[key]
        raw = new/Decimal(factor)
        if raw != raw.to_integral_value():
            raise ValueError('Outside parameter resolution: ' + key)
        if new == old:
            continue
        data = raw.to_integral_value()
        patches.setdefault(pid, []).append((key, offset,
            int(data).to_bytes(width,'big',signed=signed)))
        changes.append((key, old, new))
    current = dict(state)
    steps = []
    for pid in sorted(patches):
        expected = dict(current)
        data = bytearray(current[pid])
        for key, offset, payload in patches[pid]:
            data[offset:offset+len(payload)] = payload
        if pid in (12,14) and data[3] > data[4]:
            raise ValueError('Supply minimum exceeds maximum')
        expected[pid] = bytes(data)
        for key, offset, payload in patches[pid]:
            mirror = MIRRORS.get(key)
            if mirror is None:
                continue
            mid, pos = mirror
            if len(current.get(mid,b'')) != READ_LENGTHS[mid]:
                continue
            # Initial mismatch is not repaired by an unsolicited mirror write.
            # Expect only the observed mirror behavior when copies agree.
            if current[mid][pos:pos+len(payload)] == current[pid][offset:offset+len(payload)]:
                other = expected[mid]
                expected[mid] = other[:pos]+payload+other[pos+len(payload):]
        steps.append((pid, tuple(current.items()), tuple(expected.items())))
        current = expected
    return Draft(identity, READ_LENGTHS[1], tuple(state.items()),
                 tuple(current.items()), tuple(changes), tuple(steps),
                 expanded=True,
                 experimental_firmware=(firmware_version(snapshot)!='2.15'
                                        or inspection_profile(snapshot)!='modern'),
                 partial_layout=layout, experimental_settings=True)
