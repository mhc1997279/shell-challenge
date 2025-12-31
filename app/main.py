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

        # --- handle redirections (stdout: >, 1>), (stderr: 2>) ---
        redirect_out_path = None
        redirect_err_path = None

        # stderr redirection
        if "2>" in parts:
            idx = parts.index("2>")
            # if malformed, just ignore redirect and continue parsing command
            if idx + 1 < len(parts):
                redirect_err_path = parts[idx + 1]
            parts = parts[:idx] + parts[idx + 2:]

        # stdout redirection
        if ">" in parts:
            idx = parts.index(">")
            if idx + 1 < len(parts):
                redirect_out_path = parts[idx + 1]
            parts = parts[:idx]
        elif "1>" in parts:
            idx = parts.index("1>")
            if idx + 1 < len(parts):
                redirect_out_path = parts[idx + 1]
            parts = parts[:idx]

        if not parts:
            continue

        cmd = parts[0]

        # helper: write output either to terminal or file
        def write_out(text: str):
            if redirect_out_path is None:
                sys.stdout.write(text)
                sys.stdout.flush()
            else:
                with open(redirect_out_path, "w") as f:
                    f.write(text)

        # helper: write errors either to terminal stderr or file (2>)
        def write_err(text: str):
            if redirect_err_path is None:
                sys.stderr.write(text)
                sys.stderr.flush()
            else:
                # create/overwrite file
                with open(redirect_err_path, "w") as f:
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
                    write_err("cd: ~: No such file or directory\n")
                    continue
                target = home

            try:
                os.chdir(target)
            except (FileNotFoundError, NotADirectoryError):
                write_err(f"cd: {parts[1]}: No such file or directory\n")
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
                    # "type" not-found is normal output in your implementation; keep it on stdout
                    write_out(f"{target}: not found\n")
            continue

        # external programs
        exe_path = find_executable(cmd)
        if exe_path is None:
            write_err(f"{cmd}: command not found\n")
            continue

        # Run external with proper redirections.
        out_f = None
        err_f = None
        try:
            if redirect_out_path is not None:
                out_f = open(redirect_out_path, "w")
            if redirect_err_path is not None:
                err_f = open(redirect_err_path, "w")

            subprocess.run(
                [cmd, *parts[1:]],
                executable=exe_path,
                stdout=out_f if out_f is not None else None,   # default: terminal
                stderr=err_f if err_f is not None else None,   # default: terminal
                check=False
            )
        finally:
            if out_f is not None:
                out_f.close()
            if err_f is not None:
                err_f.close()

if __name__ == "__main__":
    main()
