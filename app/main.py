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

def parse_args(line):
    args = []
    current = []
    in_single = False
    in_double = False

    i = 0
    while i < len(line):
        ch = line[i]

        # backslash escaping ONLY outside quotes
        if not in_single and not in_double and ch == "\\":
            i += 1
            if i < len(line):
                current.append(line[i])  # take next char literally
                i += 1
            continue

        # toggle single quotes only if not inside double quotes
        if ch == "'" and not in_double:
            in_single = not in_single
            i += 1
            continue

        # toggle double quotes only if not inside single quotes
        if ch == '"' and not in_single:
            in_double = not in_double
            i += 1
            continue

        # whitespace splits args only when not in any quotes
        if not in_single and not in_double and ch.isspace():
            if current:
                args.append("".join(current))
                current = []

            # skip consecutive whitespace
            i += 1
            while i < len(line) and line[i].isspace():
                i += 1
            continue

        # normal character
        current.append(ch)
        i += 1

    if current:
        args.append("".join(current))

    return args

def main():
    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        line = sys.stdin.readline()
        if line == "":
            break

        line = line.rstrip("\n")
        if line.strip() == "":
            continue

        parts = parse_args(line)
        if not parts:
            continue

        cmd = parts[0]

        if cmd == "exit":
            return

        elif cmd == "echo":
            print(" ".join(parts[1:]))
            continue

        elif cmd == "pwd":
            print(os.getcwd())
            continue

        elif cmd == "cd":
            if len(parts) < 2:
                continue

            target = parts[1]

            if target == "~":
                home = os.environ.get("HOME")
                if home is None:
                    print("cd: ~: No such file or directory")
                    continue
                target = home

            try:
                os.chdir(target)
            except (FileNotFoundError, NotADirectoryError):
                print(f"cd: {parts[1]}: No such file or directory")
            continue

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

        subprocess.run([cmd, *parts[1:]], executable=exe_path, check=False)

if __name__ == "__main__":
    main()
