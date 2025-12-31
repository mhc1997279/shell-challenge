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

        # backslash escaping OUTSIDE quotes: \X -> X
        if not in_single and not in_double and ch == "\\":
            i += 1
            if i < len(line):
                current.append(line[i])
                i += 1
            continue

        # backslash behavior INSIDE double quotes:
        # \" -> "   and   \\ -> \
        # otherwise keep "\" literally
        if in_double and not in_single and ch == "\\":
            if i + 1 < len(line) and line[i + 1] in ['\\', '"']:
                current.append(line[i + 1])
                i += 2
            else:
                current.append("\\")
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

            i += 1
            while i < len(line) and line[i].isspace():
                i += 1
            continue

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

        # --- handle stdout redirection ( > and 1> ) ---
        redirect_path = None
        if ">" in parts:
            idx = parts.index(">")
            redirect_path = parts[idx + 1]
            parts = parts[:idx]
        elif "1>" in parts:
            idx = parts.index("1>")
            redirect_path = parts[idx + 1]
            parts = parts[:idx]

        if not parts:
            continue

        cmd = parts[0]

        # helper: write output either to terminal or file
        def write_out(text):
            if redirect_path is None:
                sys.stdout.write(text)
                sys.stdout.flush()
            else:
                with open(redirect_path, "w") as f:
                    f.write(text)

        if cmd == "exit":
            return

        elif cmd == "echo":
            write_out(" ".join(parts[1:]) + "\n")
            continue

        elif cmd == "pwd":
            write_out(os.getcwd() + "\n")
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
                write_out(f"{target} is a shell builtin\n")
            else:
                found = find_executable(target)
                if found is not None:
                    write_out(f"{target} is {found}\n")
                else:
                    write_out(f"{target}: not found\n")
            continue

        # external programs
        exe_path = find_executable(cmd)
        if exe_path is None:
            print(f"{cmd}: command not found")
            continue

        if redirect_path is None:
            subprocess.run([cmd, *parts[1:]], executable=exe_path, check=False)
        else:
            with open(redirect_path, "w") as f:
                subprocess.run(
                    [cmd, *parts[1:]],
                    executable=exe_path,
                    stdout=f,        # redirect stdout only
                    check=False
                )

if __name__ == "__main__":
    main()
