from rich import inspect
import subprocess


with open('out.txt', 'w') as f:
	results = subprocess.run(["ls", "-l", "/home/user"], stdout=f, stderr=subprocess.PIPE, text=True)

#subprocess.Popen(...)

