# __main__.py

import sys
import os
import subprocess

from zootoke.main import run_code
from zootoke.tokenizer import tokenize

def new_project(name):
    os.makedirs(name, exist_ok=True)
    with open(os.path.join(name, "main.ztk"), "w") as f:
        f.write("""program main

function main()
    print "hello world"
end function
""")
    with open(os.path.join(name, "test1.ztk"), "w") as f:
        f.write("""function test()
    print "this is a test"
end function
""")
    print(f"✅ Project '{name}' created!")

def translate_to_python(code):
    lines = code.strip().split('\n')
    output = ["def main():"]

    for line in lines:
        line = line.strip()
        if line.startswith("print "):
            value = line[6:].strip()
            output.append(f"    print({value})")

        elif line.startswith("set "):
            parts = line[4:].split('=')
            var = parts[0].strip()
            val = parts[1].strip()
            output.append(f"    {var} = {val}")

        elif line.startswith("input "):
            var = line[6:].strip()
            output.append(f"    {var} = input('{var}: ')")

    output.append("")
    output.append("if __name__ == '__main__':")
    output.append("    main()")
    return '\n'.join(output)

def build_project(file_path):
    if not os.path.exists(file_path):
        print("❌ File not found:", file_path)
        return
    with open(file_path, 'r') as f:
        code = f.read()
    py_code = translate_to_python(code)
    py_file = file_path.replace(".ztk", ".py")
    with open(py_file, "w") as f:
        f.write(py_code)
    os.system(f"pyinstaller --onefile {py_file}")

def debug_project(file_path):
    if not os.path.exists(file_path):
        print("❌ File not found:", file_path)
        return
    with open(file_path, 'r') as f:
        code = f.read()
    py_code = translate_to_python(code)
    temp_file = "__debug_temp__.py"
    with open(temp_file, "w") as f:
        f.write(py_code)
    os.system(f"python {temp_file}")
    os.remove(temp_file)

def install_package(package_name):
    repo_url = f"https://github.com/joshiayaansh/ztk-packages.git"
    target_dir = os.path.join("packages", package_name)

    if os.path.exists(target_dir):
        print(f"⚠️ Package '{package_name}' is already installed at {target_dir}")
        return

    # Make sure packages directory exists
    os.makedirs("packages", exist_ok=True)

    print(f"⬇️ Installing package '{package_name}' from {repo_url}...")

    # Clone only the folder for the package using sparse checkout
    # (requires git >= 2.25)
    try:
        subprocess.run(["git", "init", target_dir], check=True)
        subprocess.run(["git", "-C", target_dir, "remote", "add", "-f", "origin", repo_url], check=True)
        subprocess.run(["git", "-C", target_dir, "config", "core.sparseCheckout", "true"], check=True)

        sparse_file = os.path.join(target_dir, ".git", "info", "sparse-checkout")
        with open(sparse_file, "w") as f:
            f.write(f"{package_name}/*\n")

        subprocess.run(["git", "-C", target_dir, "pull", "origin", "main"], check=True)

        print(f"✅ Package '{package_name}' installed successfully in '{target_dir}'")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install package '{package_name}': {e}")
        # Cleanup partial directory on failure
        if os.path.exists(target_dir):
            import shutil
            shutil.rmtree(target_dir)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  zt new [project_name]")
        print("  zt build [file.ztk]")
        print("  zt debug [file.ztk]")
        print("  zt install [package_name]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "new" and len(sys.argv) == 3:
        new_project(sys.argv[2])
    elif cmd == "build" and len(sys.argv) == 3:
        build_project(sys.argv[2])
    elif cmd == "debug" and len(sys.argv) == 3:
        debug_project(sys.argv[2])
    elif cmd == "install" and len(sys.argv) == 3:
        install_package(sys.argv[2])
    else:
        print("❌ Invalid command or arguments")
