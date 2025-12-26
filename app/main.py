import sys
import os

builtin = {"echo", "exit", "type"}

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
        sys.stdout.write("$ ")
        sys.stdout.flush()

        command = input().strip()

        if command == "":
            continue

        list_command = command.split()
        cmd = list_command[0]

        if cmd == "exit":
            return

        if cmd == "echo":
            print(" ".join(list_command[1:]))
            continue

        if cmd == "type":
            if len(list_command) < 2:
                continue

            target = list_command[1]

            if target in builtin:
                print(f"{target} is a shell builtin")

            else:
                found = find_executable(target)
                if found is not None:
                    print(f"{target} is {found}")
                else:
                    print(f"{target}: not found")

            continue

        else:
            print(f"{command}: command not found")


if __name__ == "__main__":
    main()
