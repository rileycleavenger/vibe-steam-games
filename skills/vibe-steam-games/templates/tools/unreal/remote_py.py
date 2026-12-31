"""Runs Python in the open editor (this PC only; Config/DefaultEngine.ini turns it on), and prints what it says.

  py tools/unreal/remote_py.py <file.py> [args]
  py tools/unreal/remote_py.py -c "<one statement>"

Without an open editor: py tools/game.py python <file.py>. Exit code 1 if it raised.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import game  # noqa: E402


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    sys.path.insert(0, os.path.join(game.engine(), "Engine", "Plugins", "Experimental", "PythonScriptPlugin", "Content", "Python"))
    import remote_execution

    if argv[0] == "-c":
        command, mode = " ".join(argv[1:]), remote_execution.MODE_EXEC_STATEMENT
    else:
        command, mode = " ".join([os.path.abspath(argv[0]).replace("\\", "/"), *argv[1:]]), remote_execution.MODE_EXEC_FILE
    remote = remote_execution.RemoteExecution()
    remote.start()
    try:
        end = time.time() + 10
        while not remote.remote_nodes and time.time() < end:
            time.sleep(0.1)
        if not remote.remote_nodes:
            print("No editor found: is the project open?")
            return 1
        remote.open_command_connection(remote.remote_nodes[0]["node_id"])
        result = remote.run_command(command, unattended=True, exec_mode=mode)
        for line in result.get("output", []):
            print(line.get("output", "").rstrip())
        if result.get("result") not in (None, "None", ""):
            print(result["result"])
        return 0 if result.get("success") else 1
    finally:
        remote.stop()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
