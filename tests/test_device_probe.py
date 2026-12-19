import unittest
from unittest.mock import patch
from tools import device_probe
class DeviceProbeTests(unittest.TestCase):
    def test_unauthorized_and_multiple(self):
        for v in ("List of devices attached\n","List of devices attached\nabc\tunauthorized\n",
                  "List of devices attached\na\tdevice\nb\tdevice\n"):
            with patch.object(device_probe,"run_adb",return_value=v),self.assertRaises(RuntimeError):
                device_probe.choose_device("adb")
    def test_explicit_selection(self):
        with patch.object(device_probe,"run_adb",return_value="List of devices attached\na\tdevice\nb\tdevice\n"):
            self.assertEqual(device_probe.choose_device("adb","b"),"b")
    def test_profile_no_serial(self):
        def fake(adb,args,optional=False):
            if args==["devices"]: return "List of devices attached\nsecret-serial\tdevice\n"
            if "getprop" in args:
                return {"ro.product.model":"Vivo test fixture","ro.build.version.sdk":"35",
                        "ro.product.cpu.abilist":"arm64-v8a","ro.product.manufacturer":"fixture"}.get(args[-1],"")
            if args[-1]=="/proc/meminfo": return "MemTotal:       4000000 kB\n"
            if args[-1]=="/data": return "Filesystem 1K-blocks Used Available Use% Mounted on\n/dev/fake 4000 1000 3000 25% /data"
            if args[-1]=="battery": return "  level: 85\n  temperature: 315\n"
            return "fixture"
        with patch.object(device_probe,"run_adb",side_effect=fake):
            result=device_probe.probe("adb")
        self.assertNotIn("secret-serial",str(result))
        self.assertEqual(result["data_available_kib"],3000)
        self.assertEqual(result["mem_total_kib"],4000000)
        self.assertEqual(result["battery"]["level"],85)
