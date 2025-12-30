import sys
import os
import subprocess

builtin = {"echo", "exit", "type", "pwd", "cd"}

def find_executable(cmd):
    path_env = os.environ.get("PATH", "")
    for directory in path_env.split(os.pathsep):
        if directory == "":
            continue
        full_path = os.path.join(directory, cmd)
        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
            return full_path
    return None


def main():
    while True:
        # prompt
        sys.stdout.write("$ ")
        sys.stdout.flush()

        line = sys.stdin.readline()
        if line == "":
            break  # EOF

        line = line.strip()
        if line == "":
            continue

        parts = line.split()
        cmd = parts[0]

        # exit builtin
        if cmd == "exit":
            return

        # echo builtin
        elif cmd == "echo":
            print(" ".join(parts[1:]))
            continue

        # pwd builtin
        elif cmd == "pwd":
            print(os.getcwd())
            continue

        # cd builtin (absolute + relative paths)
        elif cmd == "cd":
            if len(parts) < 2:
                continue

            target = parts[1]
            try:
                os.chdir(target)
            except (FileNotFoundError, NotADirectoryError):
                print(f"cd: {target}: No such file or directory")
            continue

        # type builtin
        elif cmd == "type":
            if len(parts) < 2:
                continue

            target = parts[1]

            if target in builtin:
                print(f"{target} is a shell builtin")
            else:
                found = find_executable(target)
                if found is not None:
                    print(f"{target} is {found}")
                else:
                    print(f"{target}: not found")
            continue

        # external programs
        exe_path = find_executable(cmd)
        if exe_path is None:
            print(f"{cmd}: command not found")
            continue

        subprocess.run(
            [cmd, *parts[1:]],
            executable=exe_path,
            check=False
        )


if __name__ == "__main__":
    main()
