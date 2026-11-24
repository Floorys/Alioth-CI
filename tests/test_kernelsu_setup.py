"""Exercise the automatic KSU installer without network or kernel sources."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BASH = (r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt"
        else shutil.which("bash"))


class KernelSUSetupTest(unittest.TestCase):
    def run_setup(self, fork, method):
        action = (ROOT / ".github/workflows/build-ready/action.yml").read_text(encoding="utf-8")
        step = action.split("      - name: Set KernelSU\n", 1)[1].split("      - name:", 1)[0]
        script = "\n".join(line[10:] for line in step.split("        run: |\n", 1)[1].splitlines())
        values = {"KERNELSU_AUTO_GET": "true", "KERNELSU_AUTO_FORK": fork,
                  "KERNELSU_METHOD": method, "SUSFS_ENABLE": "false"}
        script = re.sub(r"\$\{\{ env\.(\w+) \}\}", lambda m: values.get(m[1], ""), script)
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            workspace = Path(tmp)
            drivers = workspace / "device_kernel/drivers"
            drivers.mkdir(parents=True)
            (drivers / "Makefile").write_text("# drivers\n")
            (drivers / "Kconfig").write_text("menu \"Drivers\"\nendmenu\n")
            # Mock clone/setup only; execute the real routing and driver integration.
            mocks = '''set -eu
            git() { printf '%s\\n' "$*" >> "$GITHUB_WORKSPACE/commands"; mkdir -p "${@: -1}/kernel"; }
            curl() { printf '%s\\n' "curl $*" >> "$GITHUB_WORKSPACE/commands"; printf 'true\\n'; }
            '''
            env = dict(os.environ, GITHUB_WORKSPACE=workspace.as_posix(),
                       GITHUB_ENV=(workspace / "env").as_posix())
            subprocess.run([BASH, "-c", mocks + script], env=env, check=True,
                           stdout=subprocess.DEVNULL)
            commands = (workspace / "commands").read_text()
            if method == "manual" or fork == "sukisu":
                self.assertIn("clone https://github.com/", commands)
                self.assertNotIn("curl ", commands)
                self.assertIn("obj-$(CONFIG_KSU) += kernelsu/", (drivers / "Makefile").read_text())
                self.assertIn('source "drivers/kernelsu/Kconfig"', (drivers / "Kconfig").read_text())
                if fork == "sukisu":
                    self.assertIn("SukiSU-Nova/SukiSU-Nova.git -b builtin KernelSU", commands)
            else:
                self.assertIn("curl -sSL https://raw.githubusercontent.com/", commands)
                self.assertNotIn("clone ", commands)

    def test_installation_routes(self):
        for fork in ("sukisu", "bakasu", "next", "xxksu", "rsuntk"):
            for method in ("shell", "manual"):
                with self.subTest(fork=fork, method=method):
                    self.run_setup(fork, method)


if __name__ == "__main__":
    unittest.main()
