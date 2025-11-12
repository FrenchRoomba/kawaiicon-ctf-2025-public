import subprocess
from dataclasses import dataclass

START = b'kawaiicon{'

@dataclass
class Node:
    value: int
    target: int

if __name__ == "__main__":
    data = subprocess.check_output(['objdump', '-Mintel', '-D', '../src/graph_me_up_inside']).decode()
    data = data.splitlines()
    curr_line = 0
    
    nodes: dict[int, tuple[int, list[Node]]] = {}

    for i in range(127):
        while 'eax,0xff' not in data[curr_line]:
            curr_line += 1

        node_addr = int(data[curr_line].split(':')[0].strip(), 16)
        node_connections = []

        for j in range(255):
            while 'jmp    0x' not in data[curr_line]:
                curr_line += 1

            # prune illegal nodes at the start
            c = 255 - j
            if i < len(START) and c != START[i]:
                curr_line += 1
                continue

            target = int(data[curr_line].split(' ')[-1][2:], 16)

            node_connections.append(Node(c, target))

            curr_line += 1

        while 'mov    edi' not in data[curr_line]:
            curr_line += 1

        exit_code = int(data[curr_line].split(',')[-1][2:])
        nodes[node_addr] = (exit_code, node_connections)

    flag_bytes = bytearray()

    for addr, (ec, ns) in nodes.items():
        if ec == 0:
            break

        ns.sort(key=lambda x: x.target)

        # get the minimum node
        while ns[0].target <= addr:
            ns.pop(0)

        flag_bytes.append(ns[0].value)

    print(flag_bytes.decode())
