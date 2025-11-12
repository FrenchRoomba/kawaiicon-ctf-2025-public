#!/usr/bin/env nix-shell
#! nix-shell --pure -I nixpkgs=https://github.com/NixOS/nixpkgs/archive/c23193b943c6c689d70ee98ce3128239ed9e32d1.tar.gz -i python3 -p python3 -p python3Packages.pwntools
from pwn import *

host,port = sys.argv[1].split(":")
port = int(port)
io = remote(host, port)

SOLUTIONS = [[y[0] + " " + y[1] for y in x.split(",")] for x in [
    "00,01,02,03,04,05,15,14,13,12,11,10,20,21,22,23,24,25,35,34,33,32,31,30,40,41,42,43,44,45,55,54,53,52,51,50",
    "55,45,44,54,53,43,33,34,35,25,15,05,04,14,24,23,22,21,11,12,13,03,02,01,00,10,20,30,31,32,42,41,40,50,51,52",
    "32,33,23,22,21,31,41,42,43,44,34,24,14,13,12,11,10,20,30,40,50,51,52,53,54,55,45,35,25,15,05,04,03,02,01,00",
    "05,04,14,15,25,35,34,24,23,33,32,22,12,13,03,02,01,00,10,11,21,20,30,31,41,40,50,51,52,53,54,55,45,44,43,42",
]]

CHEAT = "-2 -3"

SOL_MAP = {
    '│ 1   3   5 7│': SOLUTIONS[0],
    '│ 7          │': SOLUTIONS[1],
    '│ 7         5│': SOLUTIONS[2],
    '│   6       7│': SOLUTIONS[3],
}

io.recvuntil('┌'.encode())
io.recvline()
line = io.recvline().decode()[:-1]

solution = [CHEAT] + SOL_MAP[line]

for line in solution:
    io.recvuntil(b'Next move: ')
    io.sendline(line.encode())

io.recvuntil(b'Have a flag:')
io.recv(1)
print(io.recvline().decode()[:-1])
