import os, subprocess, shutil

# GLOBAL CONSTANTS
APP_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.join(APP_DIR, "build")
BUILD_DEBUG_AMD64_WIN64_DIR = os.path.join(BUILD_DIR, "debug", "amd64_win64")
BUILD_DEBUG_AMD64_WIN64_OBJ_DIR = os.path.join(BUILD_DEBUG_AMD64_WIN64_DIR, "obj")
SRC_DIR = os.path.join(APP_DIR, "src")
WIN64_SDK_PATH = r"F:\DEV\devkit\win64_sdk"

LOGO_PATH = os.path.join(APP_DIR, "assets", "img")

MODE = "debug"
ARCH = "amd64"
OS = "win64"

# STATIC LIB OUTPUT (CHANGED)
LIB_NAME = "elmemorymanager.lib"
LIB_PATH = os.path.join(BUILD_DEBUG_AMD64_WIN64_DIR, LIB_NAME)

NASM_OS = "win64"

# Defines still apply (USED DURING ASSEMBLY)
DEFINES = ["EL_MODE_DEBUG", "EL_ARCH_AMD64", "EL_OS_WIN64"]

# These are NOT used for static lib creation (REMOVED FROM PIPELINE)
# LIB_PATHS = [...]
# LIBS = [...]

NASM_ARGS = []

# UTIL

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def clean_dir(path):
    if os.path.isdir(path):
        shutil.rmtree(path)

def run_cmd(cmd):
    cmd = [os.fspath(x) for x in cmd]
    print(">", " ".join(cmd))

    p = subprocess.run(
        cmd,
        cwd=APP_DIR,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    out = (p.stdout or "") + (p.stderr or "")
    if out.strip():
        print(out, end="")

    if p.returncode != 0:
        raise RuntimeError(out)

def get_src_asm_files():
    files = []
    for root, _, names in os.walk(SRC_DIR):
        for n in names:
            if n.lower().endswith(".asm"):
                files.append(os.path.join(root, n))

    files.sort()
    return files

def get_obj_path(asm_path):
    rel_asm_path = os.path.relpath(asm_path, SRC_DIR)
    rel_asm_path_no_ext = os.path.splitext(rel_asm_path)[0]
    return os.path.join(BUILD_DEBUG_AMD64_WIN64_OBJ_DIR, rel_asm_path_no_ext + ".obj")

# BUILDING

def assemble():
    ensure_dir(BUILD_DEBUG_AMD64_WIN64_OBJ_DIR)

    src_files = get_src_asm_files()
    if not src_files:
        raise RuntimeError("No ASM files found!")

    obj_files = []

    nasm_cmd = ["nasm", "-f", NASM_OS]

    for d in DEFINES:
        nasm_cmd += ["-D", d]

    for f in src_files:
        obj = get_obj_path(f)
        ensure_dir(os.path.dirname(obj))

        run_cmd([*nasm_cmd, f, "-o", obj])
        obj_files.append(obj)

    return obj_files

def archive_lib(obj_files):
    ensure_dir(BUILD_DEBUG_AMD64_WIN64_DIR)

    # Create static library (.lib) from .obj files
    run_cmd([
        "llvm-lib",
        "/nologo",
        f"/out:{LIB_PATH}",
        *obj_files
    ])

def build():
    objs = assemble()
    archive_lib(objs)
    return LIB_PATH

def main():
    print("Successfully Built Static Lib:", build(), "\n\n")

if __name__ == "__main__":
    main()