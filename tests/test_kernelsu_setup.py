"""Exercise the automatic KSU installer without network or kernel sources."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest


ROOT = Path(__file__).resolve().parents[1]
BASH = (r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt"
        else shutil.which("bash"))


class KernelSUSetupTest(unittest.TestCase):
    def run_setup(self, fork, method, susfs=False):
        action = (ROOT / ".github/workflows/build-ready/action.yml").read_text(encoding="utf-8")
        step = action.split("      - name: Set KernelSU\n", 1)[1].split("      - name:", 1)[0]
        script = "\n".join(line[10:] for line in step.split("        run: |\n", 1)[1].splitlines())
        values = {"KERNELSU_AUTO_GET": "true", "KERNELSU_AUTO_FORK": fork,
                  "KERNELSU_METHOD": method, "SUSFS_ENABLE": str(susfs).lower()}
        script = re.sub(r"\$\{\{ env\.(\w+) \}\}", lambda m: values.get(m[1], ""), script)
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            workspace = Path(tmp)
            drivers = workspace / "device_kernel/drivers"
            drivers.mkdir(parents=True)
            (drivers / "Makefile").write_text("# drivers\n")
            (drivers / "Kconfig").write_text("menu \"Drivers\"\nendmenu\n")
            # Mock clone/setup only; execute the real routing and driver integration.
            mocks = '''set -eu
            git() { printf '%s\\n' "$*" >> "$GITHUB_WORKSPACE/commands"; if [[ "$1" == "clone" ]]; then mkdir -p "${@: -1}/kernel"; fi; }
            curl() { printf '%s\\n' "curl $*" >> "$GITHUB_WORKSPACE/commands"; printf 'true\\n'; }
            '''
            env = dict(os.environ, GITHUB_WORKSPACE=workspace.as_posix(),
                       GITHUB_ENV=(workspace / "env").as_posix(),
                       NEXT_SUSFS_REPO="https://github.com/sidex15/KernelSU-Next.git",
                       NEXT_SUSFS_REV="d999a2aff11575c6e2f520129ecffb7c6058fb02")
            subprocess.run([BASH, "-c", mocks + script], env=env, check=True,
                           stdout=subprocess.DEVNULL)
            commands = (workspace / "commands").read_text()
            if fork == "next" and susfs:
                self.assertIn("clone https://github.com/sidex15/KernelSU-Next.git KernelSU-Next", commands)
                self.assertIn("-C KernelSU-Next checkout --detach d999a2aff11575c6e2f520129ecffb7c6058fb02", commands)
                self.assertNotIn("curl ", commands)
                self.assertIn("obj-$(CONFIG_KSU) += kernelsu/", (drivers / "Makefile").read_text())
                self.assertIn('source "drivers/kernelsu/Kconfig"', (drivers / "Kconfig").read_text())
            elif method == "manual" or fork == "sukisu":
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

    def test_next_susfs_uses_pinned_non_gki_fork(self):
        for method in ("shell", "manual"):
            with self.subTest(method=method):
                self.run_setup("next", method, susfs=True)

    def test_next_reboot_hook_is_idempotent(self):
        action = (ROOT / ".github/workflows/patch-no-kprobe/action.yml").read_text(encoding="utf-8")
        script = textwrap.dedent(action.split("python3 - <<'PY'\n", 1)[1].split("\n          PY", 1)[0])
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as tmp:
            kernel = Path(tmp) / "kernel"
            kernel.mkdir()
            reboot = kernel / "reboot.c"
            reboot.write_text("SYSCALL_DEFINE4(reboot, int, magic1, int, magic2, unsigned int, cmd,\n"
                              "              void __user *, arg)\n{\n\tint ret = 0;\n\treturn ret;\n}\n")
            subprocess.run([sys.executable, "-c", script], cwd=tmp, check=True)
            patched = reboot.read_text()
            self.assertIn("ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);", patched)
            subprocess.run([sys.executable, "-c", script], cwd=tmp, check=True)
            self.assertEqual(reboot.read_text(), patched)
            reboot.write_text("/* unsupported reboot syscall */\n")
            result = subprocess.run([sys.executable, "-c", script], cwd=tmp, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(reboot.read_text(), "/* unsupported reboot syscall */\n")


if __name__ == "__main__":
    unittest.main()
