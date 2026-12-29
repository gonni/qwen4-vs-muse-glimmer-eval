"""모델이 쓴 코드를 임시 폴더에서 돌린다: 네트워크 차단, 임시 폴더 밖 쓰기 차단(macOS sandbox-exec), 시간 제한."""
import os, shutil, subprocess, tempfile
PY = shutil.which("python3.13") or shutil.which("python3"); NODE = shutil.which("node")
def run(files, cmd, timeout=20):
    d = os.path.realpath(tempfile.mkdtemp(prefix="evalbox"))
    try:
        for k, v in files.items():
            p = os.path.realpath(os.path.join(d, k))
            if not p.startswith(d + os.sep): return False, "bad path"
            os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(v)
        prof = f'(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "{d}") (literal "/dev/null"))'
        full = (["sandbox-exec", "-p", prof] if shutil.which("sandbox-exec") else []) + cmd
        env = dict(PATH="/usr/bin:/bin", HOME=d, PYTHONDONTWRITEBYTECODE="1", LANG="en_US.UTF-8")
        try: r = subprocess.run(full, cwd=d, env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired: return False, "시간 초과"
        return r.returncode == 0, (r.stdout + r.stderr)[-3000:]
    finally: shutil.rmtree(d, ignore_errors=True)
SHIM = "\n;if(typeof module.exports==='function')module.exports={[module.exports.name]:module.exports};\n"   # module.exports = 이름 꼴도 받아 준다(문제 글이 꼴을 못박지 않았다)
def run_solution(lang, code, test):
    if lang == "js": code += SHIM
    return run({"sol.js": code, "t.js": test}, [NODE, "t.js"]) if lang == "js" else run({"sol.py": code, "t.py": test}, [PY, "t.py"])
