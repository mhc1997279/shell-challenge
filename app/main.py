import sys

builtin = {"echo", "exit", "type"}

def main():
    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        command = input().strip()

        if command == "":
            continue

        if command == "exit":
            return

        list_command = command.split()

        if list_command[0] == "echo":
            print(" ".join(list_command[1:]))
            continue

        if list_command[0] == "type":
            if len(list_command) > 1 and list_command[1] in builtin:
                print(f"{list_command[1]} is a shell builtin")
            else:
                print(f"{list_command[1]}: not found")
            continue

        print(f"{command}: command not found")

if __name__ == "__main__":
    main()
