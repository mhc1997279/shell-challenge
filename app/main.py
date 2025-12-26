import sys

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

        print(f"{command}: command not found")

if __name__ == "__main__":
    main()
