import struct
import unittest

from ci import stp
from ci.crc import crc16, crc32


class TestFrames(unittest.TestCase):
    def test_every_kind_has_one_length(self):
        self.assertEqual(set(stp.LENGTH.values()), {8, 34, 60, 519})
        for kind, n in stp.LENGTH.items():
            if n in (8, 34, 60):
                self.assertEqual(len(stp.Frame(1, kind).pack()), n)

    def test_round_trip_and_errors(self):
        f = stp.Frame(0x12, stp.K_DIAGNOSTICS, 0xBEEF, bytes(range(28)))
        b = f.pack()
        self.assertEqual(b[:4], bytes([0x12, 0x21, 0xEF, 0xBE]))     # the number little-endian
        self.assertEqual(struct.unpack("<H", b[32:])[0], crc16(b[:32]))
        self.assertEqual(stp.Frame.unpack(b), f)
        bad = bytearray(b); bad[10] ^= 1
        with self.assertRaises(ValueError):
            stp.Frame.unpack(bytes(bad))
        with self.assertRaises(ValueError):                          # a byte too many
            stp.check(b + b"\0")
        with self.assertRaises(ValueError):                          # 28 B at most
            stp.Frame(1, stp.K_DIAGNOSTICS, 0, bytes(29)).pack()
        short = stp.Frame(3, stp.K_GET_READY, 7).pack()
        self.assertEqual(short[:6], bytes([3, 0x10, 7, 0, 0, 0]))

    def test_widen(self):
        self.assertEqual(stp.widen(70000, 70000 & 0xFFFF), 70000)
        self.assertEqual(stp.widen(70000, (70000 - 5) & 0xFFFF), 69995)
        self.assertEqual(stp.widen(65535, 2), 65538)                 # past the wrap


class TestCommands(unittest.TestCase):
    def test_blink(self):
        b = stp.blink(0x05, True, 9)
        self.assertEqual(b[:6], bytes([0x05, stp.K_WRITE, 9, stp.CHIP_UNIT, stp.REG_LED, 1]))

    def test_lead_off_check(self):
        b = stp.lead_off_check(0, 7)
        self.assertEqual(b[:6], bytes([0, stp.K_WRITE, 7, stp.CHIP_UNIT, stp.REG_CHECK, 1]))

    def test_read_and_its_answer(self):
        q = stp.read(0x11, stp.CHIP_ADS, 0x01, 3, number=9)
        self.assertEqual(q, stp.Frame(0x11, 0x03, 9, bytes([1, 1, 3])).pack())
        a = stp.read_answer(stp.Frame.unpack(q), b"\xd2\xc0\xe8")
        self.assertEqual(len(a), 34)
        r = stp.Registers.unpack(a)
        self.assertEqual((r.unit, r.kind, r.number, r.chip, r.reg, r.values),
                         (0x11, 0x83, 9, 1, 1, b"\xd2\xc0\xe8"))
        with self.assertRaises(ValueError):
            stp.read(1, 1, 0, 26)

    def test_writes_and_results(self):
        one = stp.write(0x11, stp.CHIP_UNIT, stp.REG_BIAS, 1, number=4)
        self.assertEqual(len(one), 8)
        many = stp.write_many(0, stp.CHIP_ADS, 0x01, bytes(25), number=5)   # 01h-19h in one frame
        r = stp.Registers.unpack(many)
        self.assertEqual((r.kind, r.chip, r.reg, len(r.values)), (0x06, 1, 1, 25))
        ans = stp.result(stp.Frame.unpack(many), stp.NO_CHIP, unit=0x11)
        self.assertEqual(stp.Frame.unpack(ans), stp.Frame(0x11, 0x86, 5, bytes([2, 0, 0])))
        with self.assertRaises(ValueError):
            stp.write_many(1, 1, 0, bytes(26))

    def test_direct_and_the_short_ones(self):
        d = stp.Frame.unpack(stp.direct(0x11, stp.CHIP_ADS, b"\x11\x41\x00\xd2"))
        self.assertEqual(d.body[:6], bytes([1, 4, 0x11, 0x41, 0x00, 0xD2]))
        self.assertEqual(stp.short_value(stp.start(1000)), 1000)
        self.assertEqual(stp.short_value(stp.stop(70000)), 70000 & 0xFFFF)
        self.assertEqual(stp.short_value(stp.heartbeat(5)), 5)
        self.assertEqual(stp.short_value(stp.send_again(300, 2)), 300)
        self.assertEqual(stp.parse_send_again(stp.send_again(70000 & 0xFFFF, 255)),
                         (70000 & 0xFFFF, 255))
        self.assertEqual(stp.send_again(1, 1)[:2], bytes([0x41, 0x13]))
        with self.assertRaises(ValueError):
            stp.send_again(1, 0)
        self.assertEqual(stp.Frame.unpack(stp.mamka(4)).kind, 0x15)

    def test_discover_and_assign(self):
        uid = bytes(range(12))
        a = stp.Frame.unpack(stp.discover_answer(uid, stp.KIND_END))
        self.assertEqual((a.unit, a.kind, a.body[:12], a.body[12:14], a.body[14:]),
                         (0, 0x81, uid, bytes([0, stp.KIND_END]), bytes(14)))
        lined = stp.with_line(stp.discover_answer(uid, stp.KIND_EMG), 3)
        self.assertEqual(stp.parse_discover_answer(lined), (uid, 3, stp.KIND_EMG))
        self.assertEqual(stp.parse_discover_answer(stp.with_line(lined, 8))[1], 8)  # the reserve
        with self.assertRaises(ValueError):
            stp.with_line(lined, 9)
        with self.assertRaises(ValueError):
            stp.discover_answer(uid, 3)                               # a kind not yet given
        from_bata = stp.assign(uid, 0x62)                             # the slot Mamka's to deal
        self.assertEqual(stp.parse_assign(from_bata), (uid, 0x62, 0))
        frame = stp.with_slot(from_bata, 2)
        self.assertEqual(frame[0], 0)
        self.assertEqual(stp.parse_assign(frame), (uid, 0x62, 2))
        done = stp.assign_answer(stp.Frame.unpack(frame))
        self.assertEqual(stp.parse_assign_answer(done), (0x62, stp.DONE, 2))
        self.assertEqual(done[1], 0x82)
        self.assertEqual(stp.MAMKA, 0x41)
        self.assertEqual(stp.address(stp.T_GLOVE, 2), 0xE2)
        self.assertIn(0xE2, stp.SENSING)
        with self.assertRaises(ValueError):
            stp.assign(uid, stp.MAMKA, 1)                             # Mamka's is fixed
        with self.assertRaises(ValueError):
            stp.assign(uid, 0x80, 1)                                  # every unit of a type
        self.assertLess(stp.wait_us(uid), 655_360)
        self.assertNotEqual(stp.wait_us(uid), stp.wait_us(uid, 1))
        self.assertEqual(stp.wait_us(uid, 1), 10 * 0x0100)          # the first half-word
        other = uid[:10] + bytes([0, 0])                             # only the last differs
        self.assertEqual([stp.wait_us(uid, n) == stp.wait_us(other, n) for n in range(1, 7)],
                         [True] * 5 + [False])

    def test_frames_in_datagrams_and_the_found_event(self):
        frames = [stp.discover_answer(bytes([i] * 12), stp.KIND_EMG) for i in range(50)]
        ds = stp.frames_datagrams(frames)
        self.assertEqual(len(ds), 2)                                  # 43 of 34 B fit in one
        self.assertTrue(all(len(d) <= stp.DATAGRAM_MAX for d in ds))
        back = [f for d in ds for f in stp.parse_frames(stp.parse_datagram(d)[2])]
        self.assertEqual(back, frames)
        self.assertEqual(stp.parse_event(stp.event(stp.EV_FOUND, 28, 0)), (stp.EV_FOUND, 28, 0))
        self.assertIsNone(stp.parse_event(frames[0]))

    def test_bus_test(self):
        for n in (0, 1, 18, 300, 65535):
            b = stp.bus_test(0x11, n)
            self.assertEqual(struct.unpack_from("<H", b, 2)[0], n)
            self.assertEqual(stp.bus_errors(b, 0x11), (n, 0))
        seq = stp.prbs9(1022)
        self.assertEqual(stp.pattern(1), bytes(seq[28:56]))           # running on from frame 0
        bad = bytearray(stp.bus_test(0x11, 7)); bad[10] ^= 0x81; bad[20] ^= 1
        with self.assertRaises(ValueError):
            stp.check(bytes(bad))
        self.assertEqual(stp.bus_errors(bytes(bad), 0x11, 6), (7, 2))  # bytes, whatever the CRC
        bad = bytearray(stp.bus_test(0x11, 7)); bad[2] ^= 0x10         # the number itself damaged
        self.assertEqual(stp.bus_errors(bytes(bad), 0x11, 6), (7, 1))
        self.assertEqual(stp.bus_errors(stp.bus_test(0x11, 9), 0x11, 6), (9, 0))  # two lost
        self.assertEqual(stp.bus_errors(stp.bus_test(0x11, 9)[:30], 0x11, 8), (9, 4))

    def test_prbs9(self):
        s = stp.prbs9(1022)
        self.assertEqual(s[:511], s[511:])                            # the period, 511
        self.assertEqual(s[:4].hex(), "07be2e64")                     # x^9 + x^5 + 1 from all ones


class TestData(unittest.TestCase):
    def test_module_frame(self):
        ch = [-8388608, 8388607, 0, 1, -1, 12345, -12345, 7] * 2
        imu = b"\x10\x20\x30\x40\x50\x60"
        b = stp.module_data(0x05, 0x1FF, ch, imu)
        self.assertEqual(len(b), 60)
        self.assertEqual(b[4:7], b"\x80\x00\x00")                     # most significant first
        self.assertEqual(stp.parse_data(b), (5, 0x1FF, ch, imu))

    def test_steps_of_a_module_and_the_glove(self):
        own = [bytes([i] * 12) for i in range(4)]
        self.assertEqual(stp.STEP, 16)                                # 1/120 s at 1 920 SPS
        self.assertEqual(stp.frames_for(4, stp.MODULE_IMU), 8)        # frames 0-7 of the 16
        self.assertEqual(stp.frames_for(6, stp.MODULE_IMU), 12)       # a calf's with its foot
        self.assertEqual(stp.frames_for(8, stp.MODULE_IMU), 16)       # all eight: every frame
        self.assertEqual(stp.frames_for(20, stp.END_IMU), 8)          # frames 0-7
        m = stp.MODULE_IMU
        self.assertEqual(stp.imu_bytes(3, own, m), bytes([1] * 6))    # bytes 18-23: the second
        self.assertEqual(stp.imu_bytes(8, own, m), bytes(6))          # zeros after them
        asm = stp.StepAssembler(4, m)
        for c in range(32, 48):
            asm.feed(c, stp.imu_bytes(c, own, m))
        self.assertEqual(asm.steps, [(2, i, own[i]) for i in range(4)])
        glove = [bytes([i] * 12) for i in range(20)]
        asm = stp.StepAssembler(20, stp.END_IMU)
        for c in range(16):
            if c != 4:                                                # one frame lost
                asm.feed(c, stp.imu_bytes(c, glove, stp.END_IMU))
        lost = [10, 11, 12]                                           # bytes 120-149 in frame 4
        self.assertEqual([i for _, i, _ in asm.steps], [i for i in range(20) if i not in lost])
        with self.assertRaises(ValueError):
            stp.imu_bytes(0, own * 3, m)                               # 144 B in 96

    def test_a_two_chip_modules_frame(self):
        ch = list(range(16))
        imu = b"\x10\x20\x30\x40\x50\x60"
        b = stp.module_data(0x05, 7, ch, imu)
        self.assertEqual((len(b), b[1], b[52:58]), (60, 0x24, imu))
        self.assertEqual(b[28:31], b"\x00\x00\x08")                   # the second chip's first
        self.assertEqual(stp.parse_data(b), (5, 7, ch, imu))
        self.assertEqual(stp.place_len(stp.KIND_EMG, 2), 60)
        self.assertEqual(stp.place_len(stp.KIND_END, 1), 60)
        with self.assertRaises(ValueError):
            stp.module_data(1, 0, list(range(8)), bytes(6))           # one chip: no such module

    def test_the_gloves_frame(self):
        ch, imu = list(range(-4, 4)), bytes(range(30))
        b = stp.end_data(0x0C, 0x1234, ch, imu)
        self.assertEqual((len(b), b[1], b[2:4]), (60, 0x25, b"\x34\x12"))
        self.assertEqual(b[4:7], b"\xFF\xFF\xFC")                   # -4, most significant first
        self.assertEqual(b[28:58], imu)                               # the steps after the eight
        self.assertEqual(stp.parse_data(b), (0x0C, 0x1234, ch, imu))
        with self.assertRaises(ValueError):
            stp.end_data(1, 0, list(range(16)), imu)
        with self.assertRaises(ValueError):
            stp.end_data(1, 0, ch, bytes(4))

    def test_the_ends_steps(self):
        self.assertEqual((stp.END_BUSES, stp.END_BRANCHES, stp.BRANCH_IMUS, stp.END_IMUS),
                         (2, 6, 2, 24))                               # two IMUs on every SDA path
        steps = [bytes([0x40 + i] * 12) for i in range(stp.HAND_IMUS)]
        steps[3] = None                                               # one not answering
        out = stp.end_steps(steps)
        self.assertEqual(len(b"".join(out)), 288)                     # 24 IMUs, 10 frames of 30 B
        self.assertEqual(stp.frames_for(len(out), stp.END_IMU), 10)
        self.assertEqual(out[3], bytes(12))
        self.assertEqual(out[:3] + out[4:], steps[:3] + steps[4:])
        self.assertEqual(stp.frames_for(stp.END_IMUS, stp.END_IMU), 10)   # all 24: frames 0-9
        with self.assertRaises(ValueError):
            stp.end_steps([None] * 25)
        with self.assertRaises(ValueError):
            stp.end_steps([bytes(11)])

    def test_the_imus_step(self):
        # eight IMU samples at 960 Hz and sixteen ADS samples at 1 920 SPS: one step, 1/120 s
        self.assertEqual(stp.IMU_HZ / stp.IMU_SAMPLES, stp.ADS_SPS / stp.STEP)
        self.assertEqual(stp.IMU_HZ / stp.IMU_SAMPLES, 120)



class TestDiagnostics(unittest.TestCase):
    def test_round_trip(self):
        d = stp.Diagnostics(7, 31, 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFB, 0xFFFF, 0xFE, -5, 3270,
                            [132, -265, 0, 1, 2, 3])
        b = d.pack()
        self.assertEqual(b[4:19], bytes.fromhex("feffffff ffffffff fbff ffff fe fb 7f"))
        self.assertEqual(b[19:21], b"\x84\x00")                       # OUT_TEMP as the chip gives
        self.assertEqual(b[31], 0)                                    # a power-on
        self.assertEqual(stp.Diagnostics.unpack(b), d)
        self.assertFalse(d.all_well)
        self.assertTrue(stp.Diagnostics(7, 31).all_well)
        drives = stp.Diagnostics(7, 31, flags=0xF7)                   # bit 3: the bias driver on
        self.assertTrue(drives.drives_bias and drives.all_well)
        self.assertFalse(stp.Diagnostics(7, 31).drives_bias or d.drives_bias)
        w = stp.Diagnostics(7, 31, imu_temps=[1, 2], reset=stp.RESET_IWDG).pack()
        self.assertEqual(w[23:31], bytes(8))                          # zeros after two temps
        self.assertEqual(w[31], 1)                                    # byte 31: the IWDG
        self.assertEqual(stp.Diagnostics.unpack(w, imus=2).reset, stp.RESET_IWDG)
        self.assertEqual(stp.skin_word(0xFB), 0xFFFB)               # one chip: the high byte ones
        self.assertEqual(stp.skin_word(0xFF, 0x7F), 0x7FFF)
        self.assertAlmostEqual(stp.temp_c(256), 26.0, places=2)                     # LSM6DSV16X
        self.assertAlmostEqual(stp.temp_c(-2560), 15.0, places=2)

    def test_by_turns_and_bits(self):
        seen = set()
        for k in range(4):                                            # the glove's 24 in four
            seen |= set(stp.which_imus(31 + 32 * k, 24))
        self.assertEqual(seen, set(range(24)))
        self.assertEqual(list(stp.which_imus(31, 4)), [0, 1, 2, 3])
        self.assertEqual(stp.chip_bits(5, [True, True, False, True, True]), 0xFFFFFFFB)
        sq = [1000 if n % 4 < 2 else -1000 for n in range(32)]       # the tone, a square wave
        self.assertAlmostEqual(stp.tone(sq), 1000 * 2 ** 0.5, delta=1)  # its first harmonic
        self.assertAlmostEqual(stp.tone([500] * 32), 0.0)               # DC is not the tone
        self.assertEqual(stp.on_skin([10.0] * 2 + [1e6] + [10.0] * 5, 1e3), 0xFB)
        self.assertEqual(stp.mv_byte(3300), 130)


class TestTable(unittest.TestCase):
    def test_sizes(self):
        m = stp.module_table(bytes(range(12)))
        b = m.pack()
        self.assertEqual((len(b), b[0]), (27, 27))                    # two ADS1298 and four IMUs
        self.assertEqual(stp.UnitTable.unpack(b), m)
        self.assertEqual(b[17:], bytes([2, 0x01, 1, 0x06, 1, 4, 2, 2, 2, 2]))
        self.assertEqual(m.reads(), [(0x40, 25), (0x59, 2)])          # two reads
        self.assertEqual(m.chips[:2], [(0x01, stp.PART_ADS1298), (0x06, stp.PART_ADS1298)])
        e = stp.module_table(bytes(12), stp.MODULE_IMUS)              # with the extension
        self.assertEqual((len(e.pack()), e.chips[-1][0]), (31, 0x17))
        self.assertEqual(stp.UnitTable.unpack(e.pack()), e)
        with self.assertRaises(ValueError):
            stp.module_table(bytes(12), 9)
        g = stp.end_table(bytes(12))                                  # the glove's
        self.assertEqual(len(g.pack()), 45)                           # an ADS1298 and 24 IMUs
        self.assertEqual(len(g.reads()), 2)
        self.assertEqual(stp.UnitTable.unpack(g.pack()), g)
        self.assertLessEqual(stp.REG_TABLE + len(g.pack()), stp.REG_FIRMWARE)   # within 0x40-0x7F
        self.assertEqual(len(stp.end_table(bytes(12), stp.SOCK_IMUS).pack()), 25)   # one read
        with self.assertRaises(ValueError):                           # the IMUs in order only
            stp.UnitTable(1, 1, 0, bytes(12), [(0x01, 1), (0x11, 2)]).pack()
        self.assertEqual(g.chips[:2], [(0x01, stp.PART_ADS1298), (0x10, stp.PART_LSM6DSV16X)])
        self.assertEqual((g.chips[1][0], g.chips[-1][0]), (0x10, 0x27))
        full = stp.end_table(bytes(12), stp.END_IMUS)                 # every place of the board
        self.assertEqual((len(full.pack()), len(full.reads()), full.chips[-1][0]), (45, 2, 0x27))
        self.assertEqual({p for _, p in m.chips[2:] + g.chips[1:]}, {stp.PART_LSM6DSV16X})
        with self.assertRaises(ValueError):
            stp.end_table(bytes(12), 25)


class TestDatagrams(unittest.TestCase):
    def suit(self):
        data = [stp.module_data(i, 9, [i] * 16, bytes(6)) for i in range(1, 13)]   # the limbs
        data += [stp.end_data(i, 9, [i] * 8, bytes(30)) for i in range(13, 17)]  # 2 gloves, 2 socks
        data += [stp.module_data(i, 9, [i] * 16, bytes(6)) for i in range(17, 21)]  # head, trunk
        return data, [60] * 20

    def test_a_cycle(self):
        data, sizes = self.suit()
        data[3] = None                                                # a frame dropped by its CRC
        extra = [stp.result(stp.Frame.unpack(stp.get_ready(2)))]      # 8 B in a place
        d = stp.cycle_datagram(70000, data, sizes, extra)
        self.assertEqual(len(d), 1446)                                # 8 + 20 × 60 + 7 × 34
        self.assertLessEqual(len(d), stp.DATAGRAM_MAX)
        kind, cycle, payload = stp.parse_datagram(d)
        self.assertEqual((kind, cycle, len(payload)), (stp.D_CYCLE, 70000, 1438))
        got, ex = stp.parse_cycle(payload, sizes)
        self.assertEqual(got, data)
        self.assertEqual(ex, extra)
        self.assertEqual(payload[3 * 60:4 * 60], bytes(60))
        self.assertEqual(payload[13 * 60:14 * 60], data[13])
        self.assertEqual(stp.cycle_datagram(70000, data, sizes, extra, again=True)[0], stp.D_AGAIN)
        with self.assertRaises(ValueError):
            stp.cycle_datagram(0, data, sizes, extra * 8)             # seven places more
        with self.assertRaises(ValueError):
            stp.cycle_datagram(0, data, sizes[:-1], extra)
        with self.assertRaises(ValueError):
            stp.cycle_datagram(0, data, [34] * 20, extra)             # a 60 B frame in 34 B
        with self.assertRaises(ValueError):
            stp.parse_datagram(d[:-1])                                # its length is the header's

    def test_frames_one_after_another(self):
        fw = stp.fw_frames(stp.FW_MODULE, bytes(600))
        d = stp.frames_datagram(fw + [stp.heartbeat(1), stp.send_again(5, 3)])
        self.assertEqual(len(d), 8 + 2 * 519 + 8 + 8)                 # two firmware frames fit
        kind, _, payload = stp.parse_datagram(d)
        self.assertEqual(kind, stp.D_FRAMES)
        self.assertEqual(stp.parse_frames(payload), fw + [stp.heartbeat(1), stp.send_again(5, 3)])
        with self.assertRaises(ValueError):
            stp.frames_datagram(fw * 2)                               # 1 472 B at most
        with self.assertRaises(ValueError):
            stp.parse_frames(payload[:-1])


class TestFirmware(unittest.TestCase):
    def test_blocks(self):
        image = stp.image_with_crc(bytes(range(256)) * 4 + b"\x55" * 7)   # 1 035 B
        self.assertEqual(struct.unpack("<I", image[-4:])[0], crc32(image[:-4]))
        frames = stp.fw_frames(stp.FW_MAMKA, image)
        self.assertEqual([len(f) for f in frames], [519] * 3)
        f = stp.FirmwareFrame.unpack(frames[2])
        self.assertEqual((f.unit, f.firmware, f.block), (0, 6, 2))
        self.assertEqual(f.data[:11], image[1024:])
        self.assertEqual(f.data[11:16], b"\xFF" * 5)                   # to 16 B for the flash
        self.assertEqual(f.data[16:], bytes(496))
        self.assertEqual(len(stp.fw_frames(1, bytes(131072))), 256)
        self.assertEqual(len(stp.fw_frames(stp.FW_MAMKA, bytes(2097152))), 4096)   # Mamka's bank
        with self.assertRaises(ValueError):
            stp.fw_frames(stp.FW_MAMKA, bytes(2097153))

    def test_begin_and_map(self):
        r = stp.Registers.unpack(stp.fw_begin(stp.FW_MAMKA, bytes(131072), 0x0203))
        self.assertEqual((r.unit, r.chip, r.reg), (0, 0, 0x80))
        self.assertEqual(r.values, struct.pack("<BBIH", 1, 6, 131072, 0x0203))
        m = bytearray(b"\xFF" * 32); m[1] = 0b11110111
        self.assertEqual(stp.missing(bytes(m), 256), [11])
        self.assertEqual([stp.fw_windows(n) for n in (256, 257, 512, 1024, 4096)], [1, 2, 2, 4, 16])
        self.assertEqual(stp.missing(bytes(m), 600, window=2), [523])       # 512 + 11
        self.assertEqual(stp.missing(b"\xFF" * 32, 600, window=2), [])
        self.assertEqual(stp.Frame.unpack(stp.fw_window(0x11, 3)).body, bytes([0, 0x89, 3]))


class TestMamka(unittest.TestCase):
    def test_event_gps_utc_battery(self):
        e = stp.Registers.unpack(stp.event(stp.EV_PRESSED, 3, 123456))
        self.assertEqual((e.unit, e.kind, e.number, e.reg),
                         (stp.MAMKA, 0x83, 123456 & 0xFFFF, 0xC0))
        self.assertEqual(e.values, struct.pack("<BBI", 1, 3, 123456))
        self.assertEqual(len(stp.Registers.unpack(stp.gps(1, 2, 3, 4, 5, 0)).values), 12)
        self.assertEqual(stp.Registers.unpack(stp.utc(9, 10, )).reg, 0xE0)
        self.assertEqual(stp.Frame.unpack(stp.power(3)).body, bytes([0, 0x10, 3]))
        self.assertEqual(stp.Frame.unpack(stp.power(3)).unit, stp.MAMKA)
        self.assertEqual((stp.POWER_OFF, stp.POWER_DISCOVER, stp.POWER_ON), (1, 2, 6))
        bat = stp.Battery((3300, 3301, 3302, 3303), 13206, -1500, (250, 260, 270), 1 << 21 | 1, 55,
                          6600)                                       # the alarms' 32 bits
        self.assertEqual((stp.BMS_LEN, len(bat.pack())), (25, 25))    # one read
        self.assertEqual(stp.Battery.unpack(bat.pack()), bat)
        self.assertEqual(bat.pack(), stp.bms_block([3300, 3301, 3302, 3303], 13206, -1500,
                                                   [250, 260, 270], 1 << 21 | 1, 55, 6600))
        self.assertEqual(stp.parse_bms(bat.pack()), (13206, -1500))


@unittest.skipIf(stp.bootlog is None, "NIC-SDK's tools/bootlog.py not found")
class TestBootLog(unittest.TestCase):
    def test_a_record_and_its_line(self):
        b = stp.boot_start(513, 1 << 26 | 1 << 27, 0x0102, [3, 128, 1, 1, 9, 400, 0],
                           failed=0b100000, imus=7)
        p = stp.bootlog.pack(b)
        self.assertEqual(len(p), stp.BOOT_LEN)
        self.assertEqual(p[:11], bytes([0x01, 0x02, 0, 0, 0x03, 0, 0xFF, 0x10, 1, 2, 0]))
        self.assertEqual(stp.bootlog.unpack(p), b)
        self.assertIsNone(stp.bootlog.unpack(p[:-1] + bytes([p[-1] ^ 1])))
        line = stp.bootlog.line(b, stp.BOOT_NAMES_MODULE, running=True).strip()
        self.assertEqual(line, "start=513 reset=pin+bor fw=1.2.0 image=confirmed steps="
                               "clock:3,ads_reset:128,chip01_id:1,chip06_id:1,i3c1_imus:9,"
                               "i3c2_imus:400:error,extension:0 took=540ms")
        self.assertTrue(stp.bootlog.line(b, stp.BOOT_NAMES_MODULE).endswith(
            " took=540ms end=unknown imus=7\n"))            # the run over, its end not known
        end = stp.bootlog.line(stp.boot_start(1, 1 << 27, 0x0100, [1] * 7), stp.BOOT_NAMES_END)
        self.assertIn("steps=clock:1,ads_reset:1,chip01_id:1,imus_a:1,imus_b:1,imus_c:1 ", end)

    def test_a_runs_end(self):
        def ended(**how):
            b = stp.boot_end(stp.boot_start(4, 1 << 29, 0x0100, [1] * 7, trial=True), **how)
            return stp.bootlog.line(stp.bootlog.unpack(stp.bootlog.pack(b)),
                                    stp.BOOT_NAMES_MODULE).split(" took=10ms ")[1].strip()
        self.assertEqual(ended(), "end=unknown")                       # the supply leaves no note
        trial = stp.boot_start(4, 1 << 29, 0x0100, [1] * 7, trial=True)
        self.assertIn(" reset=iwdg fw=1.0.0 image=first_run ",
                      stp.bootlog.line(trial, stp.BOOT_NAMES_MODULE))
        self.assertEqual(ended(last=stp.LAST_IWDG, seconds=2520, tasks=0b101),
                         "end=watchdog tasks=5 ran=2520s")
        self.assertEqual(ended(last=stp.LAST_FAULT, seconds=60, pc=0x0800_1234,
                               fatal=stp.FATAL_BUS),
                         "end=fault fatal=bus pc=08001234 ran=60s")
        self.assertEqual(ended(last=stp.LAST_ECC, seconds=1), "end=fault fatal=ecc ran=1s")
        self.assertEqual(ended(last=stp.LAST_CLOCK, seconds=1), "end=fault fatal=clock ran=1s")
        self.assertEqual(ended(last=stp.LAST_ASKED, seconds=9), "end=restart ran=9s")
        self.assertEqual(ended(last=stp.LAST_PIN, seconds=9), "end=restart ran=9s")

    def test_the_causes_and_the_steps(self):
        self.assertEqual(stp.causes(0xFC00_0000), 0x3F)
        self.assertEqual(stp.causes(1 << 29), stp.CAUSE_IWDG)
        self.assertEqual(stp.causes(1 << 23), 0)               # RMVF is no cause
        for names in (stp.STEPS_MODULE, stp.STEPS_END):
            self.assertEqual(len(names), 12)
        self.assertEqual(sum(1 for n in stp.STEPS_MODULE if n), stp.BOOT_STEPS)
        self.assertIs(stp.boot_names(stp.KIND_EMG), stp.BOOT_NAMES_MODULE)
        self.assertIs(stp.boot_names(stp.KIND_END), stp.BOOT_NAMES_END)
        with self.assertRaises(ValueError):
            stp.boot_start(1, 0, 0x0100, [1] * 6)

    def test_read_out_on_the_line(self):
        f = stp.Frame.unpack(stp.boot_ask(0x61, 3))
        self.assertEqual(f.body, bytes([stp.CHIP_UNIT, stp.REG_BOOT, 3]))
        with self.assertRaises(ValueError):
            stp.boot_ask(0x61, 64)
        reads = [stp.Frame.unpack(r).body[:3] for r in stp.boot_reads(0x61)]
        self.assertEqual(reads, [bytes([stp.CHIP_UNIT, 0xC0, 25]), bytes([stp.CHIP_UNIT, 0xD9, 25]),
                                 bytes([stp.CHIP_UNIT, 0xF2, 14])])

    def test_a_start_that_did_not_end(self):
        whole = stp.boot_start(7, 1 << 26 | 1 << 29, 0x0100, [1, 133, 1, 1, 12, 12, 0])
        hung = stp.boot_stopped(whole, 4)                   # hung at I3C1's IMUs, the IWDG's reset
        b = stp.boot_end(hung, stp.LAST_IWDG, tasks=1)
        self.assertEqual(stp.bootlog.unpack(stp.bootlog.pack(b)), b)
        self.assertEqual(stp.bootlog.line(b, stp.BOOT_NAMES_MODULE).strip(),
                         "start=7 reset=pin+iwdg fw=1.0.0 image=confirmed steps=clock:1,"
                         "ads_reset:133,chip01_id:1,chip06_id:1,i3c1_imus:0:timeout,i3c2_imus:-,"
                         "extension:- end=watchdog tasks=1")
        cut = stp.boot_stopped(stp.boot_start(8, 1 << 27, 0x0100, [1] * 7), 2, stp.LAST_SUPPLY)
        line = stp.bootlog.line(cut, stp.BOOT_NAMES_MODULE)   # the supply's: no step marked
        self.assertIn("reset=bor ", line)
        self.assertIn("steps=clock:1,ads_reset:1,chip01_id:-,", line)
        self.assertNotIn("took=", line)

    def test_mamkas_own(self):
        rsr = 1 << 26 | 1 << 29                             # the watchdog, the suit running
        b = stp.mamka_start(212, rsr, 0x0100, [1, 41, 1, 0], failed=0b1000)
        line = stp.bootlog.line(b, stp.BOOT_NAMES_MAMKA, running=True).strip()
        self.assertEqual(line, "start=212 reset=pin+iwdg fw=1.0.0 image=confirmed "
                               "steps=clock:1,lines:41,phy:1,bms:0:error took=40ms")
        b = stp.mamka_end(stp.mamka_start(211, 0b11 << 26, 0x0100, [1, None, 1, 12], 15120),
                          "command", 5400, 20, 0, utc=1796810400)
        self.assertEqual(stp.bootlog.unpack(stp.bootlog.pack(b)), b)
        self.assertEqual(stp.bootlog.line(b, stp.BOOT_NAMES_MAMKA).strip(),
                         "start=211 reset=pin+bor fw=1.0.0 image=confirmed "
                         "utc=2026-12-09T10:00:00Z cell=15120mV "
                         "steps=clock:1,lines:-,phy:1,bms:12 took=10ms end=command "
                         "units=20 tasks=0 ran=5400s")
        f = stp.Frame.unpack(stp.boot_ask(stp.MAMKA, 1))    # on her chip 0x05, not among her events
        self.assertEqual(f.body, bytes([stp.CHIP_BOOT, stp.REG_BOOT, 1]))
        self.assertEqual([stp.Frame.unpack(r).body[:3] for r in stp.boot_reads(stp.MAMKA)],
                         [bytes([stp.CHIP_BOOT, 0xC0, 25]), bytes([stp.CHIP_BOOT, 0xD9, 25]),
                          bytes([stp.CHIP_BOOT, 0xF2, 14])])
