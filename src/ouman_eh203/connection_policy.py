"""Desktop mode and physical write policy. Selection does not prove isolation."""
PRODUCTION = 'serial'
TEST_DEVICE = 'bench'
SERIAL_MODES = (PRODUCTION, TEST_DEVICE)


def mode_label(mode, fi=False):
    return {
        PRODUCTION: ('Serial port – Production controller', 'Sarjaportti – Tuotantolaite'),
        TEST_DEVICE: ('Serial port – Test controller', 'Sarjaportti – Testilaite'),
    }[mode][int(fi)]


def mode_notice(mode, fi=False):
    if mode == TEST_DEVICE:
        return ('TEST CONTROLLER: isolated device only, loads disconnected. '
                'Every write requires explicit approval.' if not fi else
                'TESTILAITE: vain eristetty säädin, kuormat irrotettu. '
                'Jokainen kirjoitus vaatii hyväksynnän.')
    if mode == PRODUCTION:
        return ('PRODUCTION CONTROLLER: only currently accepted write paths.' if not fi else
                'TUOTANTOLAITE: vain tällä hetkellä hyväksytyt kirjoitustoiminnot.')
    return 'Simulator' if not fi else 'Simulaattori'


def production_profile(snapshot):
    from .backup import inspection_profile, firmware_version
    return (snapshot is not None and inspection_profile(snapshot) == 'modern'
            and firmware_version(snapshot) == '2.15')


def draft_allowed(mode, approved):
    from .bench_parameter import draft_write_policy
    if mode == TEST_DEVICE:
        return True
    if mode == PRODUCTION:
        return (len(approved.identity) == 9 and approved.identity[4:7] == b'203'
                and approved.identity[8] == 215
                and draft_write_policy(approved) == 'routine')
    return False


def authorize_desktop_write(mode, approved, confirmation):
    from .bench_parameter import draft_write_policy
    if not draft_allowed(mode, approved):
        raise ValueError('Write not authorized for selected connection mode')
    expected = ('APPLY' if mode == PRODUCTION else
                'BENCH EXPERIMENTAL' if draft_write_policy(approved) in ('experimental_firmware','experimental_settings')
                else 'BENCH')
    if confirmation != expected:
        raise ValueError('Controller confirmation required: ' + expected)
