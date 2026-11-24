"""stage8_w22 的进度查看器（路径已固定，不用记长命令）。

用法：
    D:\\Conda\\python.exe 1_Code\\Experiment\\stage8_w22_status.py          # 看一次
    D:\\Conda\\python.exe 1_Code\\Experiment\\stage8_w22_status.py loop     # 每 30 s 刷新

它只调用 `stage8_watch.py` 读磁盘检查点和日志，不重启、不中断拟合进程。
看一次时会重写 `_pipeline/stage8_w22/status.json|.md|.html`，刷新网页即可。
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PIPE = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline"

cmd = [sys.executable, "-X", "utf8", str(ROOT / "1_Code" / "Experiment" / "stage8_watch.py")]
cmd += ["--loop", "--every", "30"] if "loop" in sys.argv[1:] else ["--once"]
cmd += [
    "--log", str(PIPE / "stage8_w22.log"),
    "--out-dir", str(PIPE / "stage8_w22"),
    "--pid-file", str(ROOT / "_scratch" / "_stage8_w22.pid"),
    "--job-id", "stage8_w22",
    "--n-subjects", "22",
    "--prior-mean-seconds", "3396",
]
raise SystemExit(subprocess.call(cmd, cwd=ROOT))
