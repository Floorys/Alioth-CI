"""Exercise AnyKernel3 selection/packing without network or kernel sources.

LineageOS and Butterfly must be packed with the preconfigured
kaixenberg/NidhiKernel-AnyKernel3 (alioth/aliothin); E404 keeps its own
custom kvsnr113/AnyKernel3. The configured AK3_SOURCE must win over a
bundled in-tree AnyKernel3, and the Nidhi anykernel.sh must survive
packing untouched (no osm0sis template seds, no dtb file that would make
AK3 overwrite vendor_boot on alioth), while the kvsnr113 zip gets the
device-prefixed file copies its installer expects.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]
BASH = (r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt"
        else shutil.which("bash"))

AK3_URL = "https://github.com/kaixenberg/NidhiKernel-AnyKernel3.git"
E404_AK3_URL = "https://github.com/kvsnr113/AnyKernel3.git"

ZIP_TOOL = '''7za() {
  case "$1" in
    a)
      if [[ "$CORRUPT_TEST_ZIP" == "true" ]]; then
        printf 'invalid ZIP' > "$3"
      else
        "$TEST_PYTHON" -m zipfile -c "$3" "${@:4}"
      fi
      ;;
    t)
      "$TEST_PYTHON" -c 'import sys, zipfile; sys.exit(zipfile.ZipFile(sys.argv[1]).testzip() is not None)' "$2"
      ;;
    *) return 2 ;;
  esac
}
'''


def extract_step(workflow_relative, step_name):
    action = (ROOT / workflow_relative).read_text(encoding="utf-8")
    step = action.split(f"      - name: {step_name}\n", 1)[1].split("      - name:", 1)[0]
    script = "\n".join(line[10:] for line in step.split("        run: |\n", 1)[1].splitlines())
    return re.sub(r"\$\{\{ env\.(\w+) \}\}", lambda m: VALUES.get(m[1], ""), script)


VALUES = {}


@unittest.skipUnless(BASH and Path(BASH).is_file(), "Bash required")
class AnyKernel3PackTest(unittest.TestCase):
    def run_script(self, script, workspace, extra_env=None, check=True):
        env = dict(os.environ, **VALUES, GITHUB_WORKSPACE=workspace.as_posix(),
                   GITHUB_ENV=(workspace / "env").as_posix(),
                   TEST_PYTHON=Path(sys.executable).as_posix())
        if extra_env:
            env.update(extra_env)
        return subprocess.run([BASH, "-eo", "pipefail", "-c", script], env=env, check=check,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              encoding="utf-8")

    def packed_names(self, kernel):
        zips = list(kernel.glob("alioth-test-rom-*-AnyKernel3.zip"))
        self.assertEqual(len(zips), 1)
        with zipfile.ZipFile(zips[0]) as archive:
            return {f"./{name}" for name in archive.namelist()}

    def test_kernel_ak3_sources(self):
        workflow = (ROOT / ".github/workflows/build-release.yml").read_text(encoding="utf-8")
        sources = re.findall(r'AK3_SOURCE: "([^"]+)"', workflow)
        branches = re.findall(r'AK3_BRANCH: "([^"]+)"', workflow)
        self.assertEqual(len(sources), 3)  # LineageOS, E404, Butterfly
        # LineageOS and Butterfly use NidhiKernel AK3; E404 keeps kvsnr113.
        self.assertEqual(sources, [AK3_URL, E404_AK3_URL, AK3_URL])
        self.assertEqual(branches, ["master", "main", "master"])

    def test_configured_ak3_replaces_bundled_anykernel3(self):
        global VALUES
        VALUES = {"PACK_METHOD": "AnyKernel3", "AK3_SOURCE": AK3_URL,
                  "AK3_BRANCH": "master", "DEFCONFIG_FROM_BOOT": "false",
                  "CURLX": ""}
        script = extract_step(".github/workflows/build-ready/action.yml",
                              "Get Packing Tools")
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            workspace = Path(tmp)
            bundled = workspace / "device_kernel/AnyKernel3"
            bundled.mkdir(parents=True)
            (bundled / "BUNDLED").write_text("unconfigured stock template\n")
            mocks = '''git() {
              printf '%s\\n' "$*" >> "$GITHUB_WORKSPACE/commands"
              for a in "$@"; do if [ "$a" = "AnyKernel3" ]; then target="$a"; fi; done
              mkdir -p "$target"; printf 'cloned\\n' > "$target/CLONED"
            }
            '''
            self.run_script(mocks + script, workspace)
            commands = (workspace / "commands").read_text()
            self.assertIn(f"clone {AK3_URL} -b master AnyKernel3", commands)
            self.assertFalse((bundled / "BUNDLED").exists())
            self.assertTrue((bundled / "CLONED").exists())

    def test_nidhikernel_zip_keeps_config_and_skips_dtb(self):
        global VALUES
        VALUES = {"AK3_SOURCE": AK3_URL, "AK3_BRANCH": "master",
                  "PACK_METHOD": "AnyKernel3",
                  "PACK_KMODULES": "false", "KERNEL_ARCH": "arm64",
                  "DEVICE_CODENAME": "alioth", "ROM_TEXT": "test-rom",
                  "GENERATE_DTB": "false", "GENERATE_CHIP": "qcom"}
        script = extract_step(".github/workflows/pack-process/action.yml",
                              "Make AnyKernel3 Flasher")
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            workspace = Path(tmp)
            kernel = workspace / "device_kernel"
            ak3 = kernel / "AnyKernel3"
            (ak3 / "META-INF/com/google/android").mkdir(parents=True)
            (ak3 / "tools").mkdir()
            anykernel = """properties() { '
kernel.string=NidhiKernel for POCO F3 / Mi 11X / Redmi K40 (alioth)
do.devicecheck=1
do.modules=0
device.name1=alioth
device.name2=aliothin
'; }
block=/dev/block/bootdevice/by-name/boot;
is_slot_device=1;
"""
            (ak3 / "anykernel.sh").write_text(anykernel)
            (ak3 / "tools/ak3-core.sh").write_text("# dummy\n")
            (ak3 / "META-INF/com/google/android/update-binary").write_text("# dummy\n")

            boot = kernel / "out/arch/arm64/boot"
            boot.mkdir(parents=True)
            (boot / "Image.gz-dtb").write_text("kernel\n")
            (boot / "dtbo.img").write_text("dtbo\n")
            (boot / "dtb").write_text("must not be packed for alioth\n")

            (ak3 / "anykernel.sh").write_bytes(anykernel.replace("do.devicecheck=1", "do.devicecheck=0").encode())
            result = self.run_script(ZIP_TOOL + script, workspace, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("device check is missing or incorrect", result.stdout)
            (ak3 / "anykernel.sh").write_bytes(anykernel.encode())

            result = self.run_script(ZIP_TOOL + script, workspace,
                                     {"CORRUPT_TEST_ZIP": "true"}, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("ZIP integrity check failed", result.stdout)
            self.assertFalse(list(kernel.glob("*.zip")))
            self.assertFalse((workspace / "env").exists())

            self.run_script(ZIP_TOOL + script, workspace)

            packed = self.packed_names(kernel)
            self.assertIn("./anykernel.sh", packed)
            self.assertIn("./Image.gz-dtb", packed)
            self.assertIn("./dtbo.img", packed)
            self.assertIn("./tools/ak3-core.sh", packed)
            # dtb would make Nidhi AK3 overwrite vendor_boot on alioth.
            self.assertNotIn("./dtb", packed)
            self.assertNotIn("./alioth-Image", packed)
            self.assertNotIn("./alioth-dtbo.img", packed)

            result = (ak3 / "anykernel.sh").read_text()
            self.assertIn("do.devicecheck=1", result)
            self.assertIn("device.name1=alioth", result)
            self.assertIn("device.name2=aliothin", result)
            self.assertIn("bootdevice/by-name/boot", result)
            self.assertIn("do.modules=0", result)

    def test_e404_kvsnr113_zip_gets_prefixed_copies_and_dtb(self):
        global VALUES
        VALUES = {"AK3_SOURCE": E404_AK3_URL, "AK3_BRANCH": "main",
                  "PACK_METHOD": "AnyKernel3",
                  "PACK_KMODULES": "false", "KERNEL_ARCH": "arm64",
                  "DEVICE_CODENAME": "alioth", "ROM_TEXT": "test-rom",
                  "GENERATE_DTB": "false", "GENERATE_CHIP": "qcom"}
        script = extract_step(".github/workflows/pack-process/action.yml",
                              "Make AnyKernel3 Flasher")
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            workspace = Path(tmp)
            kernel = workspace / "device_kernel"
            ak3 = kernel / "AnyKernel3"
            (ak3 / "META-INF/com/google/android").mkdir(parents=True)
            (ak3 / "tools").mkdir()
            # Lines the pack-process kvsnr113 seds target.
            anykernel = """devicename=placeholder
mv *-Image $home/Image
mv *-dtb $home/dtb
mv *-dtbo.img $home/dtbo.img
"""
            (ak3 / "anykernel.sh").write_text(anykernel)
            (ak3 / "tools/ak3-core.sh").write_text("# dummy\n")
            (ak3 / "META-INF/com/google/android/update-binary").write_text("# dummy\n")

            boot = kernel / "out/arch/arm64/boot"
            boot.mkdir(parents=True)
            (boot / "Image.gz-dtb").write_text("kernel\n")
            (boot / "dtbo.img").write_text("dtbo\n")
            (boot / "dtb").write_text("dtb\n")

            self.run_script(ZIP_TOOL + script, workspace)

            packed = self.packed_names(kernel)
            self.assertIn("./Image.gz-dtb", packed)
            self.assertIn("./dtbo.img", packed)
            # Unlike NidhiKernel AK3, kvsnr113 gets dtb + prefixed copies.
            self.assertIn("./dtb", packed)
            self.assertIn("./alioth-dtb", packed)
            self.assertIn("./alioth-dtbo.img", packed)

            result = (ak3 / "anykernel.sh").read_text()
            self.assertIn("devicename=alioth", result)
            self.assertIn("[ -f *-Image ] && mv *-Image $home/Image", result)


if __name__ == "__main__":
    unittest.main()
