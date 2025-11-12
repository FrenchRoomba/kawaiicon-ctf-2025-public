import tqdm
import sys
from array import array

maxi = 0

def run(target_pattern, xaddr):
    global maxi
    start_state = 1
    lfsr = start_state

    def bitslice(idx, xs):
        return [(x >> idx) & 1 for x in xs]

    def slice_to_num(s):
        assert len(s) == 32
        return int("".join([str(x) for x in s]), 2)

    leftmask  = slice_to_num([1]*16 + [0]*16)
    rightmask = slice_to_num([0]*16 + [1]*16)

    def shuffle(bits, sidx):
        idxmap = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31],
            [0, 16, 1, 17, 2, 18, 3, 19, 4, 20, 5, 21, 6, 22, 7, 23, 8, 24, 9, 25, 10, 26, 11, 27, 12, 28, 13, 29, 14, 30, 15, 31],
            [0, 8, 16, 24, 1, 9, 17, 25, 2, 10, 18, 26, 3, 11, 19, 27, 4, 12, 20, 28, 5, 13, 21, 29, 6, 14, 22, 30, 7, 15, 23, 31],
            [0, 4, 8, 12, 16, 20, 24, 28, 1, 5, 9, 13, 17, 21, 25, 29, 2, 6, 10, 14, 18, 22, 26, 30, 3, 7, 11, 15, 19, 23, 27, 31],
        ]

        res = [None]*32
        assert len(bits) == 32
        for i in range(32):
            res[i] = bits[idxmap[sidx][i]]
        return res

    todo = {(b,r) for b in range(16) for r in [False, True]}

    for rnd in range(2**16 + 1):
        # 32 bit:
        # bit = (lfsr ^ (lfsr >> 1) ^ (lfsr >> 21) ^ (lfsr >> 31)) & 1

        bit = ((lfsr >> 10) ^ (lfsr >> 12) ^ (lfsr >> 13) ^ (lfsr >> 15)) & 1
        lfsr = ((lfsr << 1) | bit) & 0xFFFFFFFF

        if lfsr == start_state:
            sys.exit(1)
            break

        bits = [(lfsr >> (31-idx)) & 1 for idx in range(32)]

        for target_bit in range(16):
            target_arr = bitslice(target_bit, target_pattern)
            target = slice_to_num(target_arr)

            for shufidx in range(4):
                shuffed = slice_to_num(shuffle(bits, shufidx))

                if shuffed & leftmask == target & leftmask:
                    if (target_bit,False) in todo:
                        # print(f"left match for bit {target_bit} ({hex(target)}) using S{shufidx} after {rnd} rounds: {hex(lfsr)} (shuf: {hex(shuffed)})")
                        print(f"if (i == {rnd}) capture({target_bit}, {shufidx}, {xaddr}, 0);")
                        maxi = max(maxi, rnd)
                        todo.remove((target_bit,False))

                # print(hex(shuffed & rightmask))
                if shuffed & rightmask == target & rightmask:
                    if (target_bit,True) in todo:
                        # print(f"right match for bit {target_bit} ({hex(target)}) using S{shufidx} after {rnd} rounds: {hex(lfsr)} (shuf: {hex(shuffed)})")
                        print(f"if (i == {rnd}) capture({target_bit}, {shufidx}, {xaddr}, 1);")
                        maxi = max(maxi, rnd)
                        todo.remove((target_bit,True))
        if len(todo) == 0:
            return



        # if lfsr == target:
        #     print(f"exact match for bit {target_bit} after {rnd} rounds: {hex(lfsr)}")

        # if lfsr & leftmask == target:
        #     print(f"left match for bit {target_bit} after {rnd} rounds: {hex(lfsr)}")

        # if lfsr & rightmask == target:
        #     print(f"right match for bit {target_bit} after {rnd} rounds: {hex(lfsr)}")


lut = [106, 191, 78, 89, 56, 115, 144, 230, 31, 205, 212, 130, 31, 134, 47, 223, 88, 58, 186, 48, 243, 246, 52, 141, 222, 114, 56, 30, 224, 47, 45, 78, 247, 58, 193, 92, 186, 170, 171, 129, 72, 0, 174, 168, 10, 196, 225, 81, 153, 11, 13, 181, 72, 64, 82, 89, 146, 101, 64, 133, 148, 226, 2, 207]
flag = open("flag.txt", "r").read().strip()

flagbits = [(ord(c) >> idx) & 1 for c in flag for idx in range(8)]

target = [lut[int("".join(map(str,(reversed(flagbits[i:i+5])))), 2)] for i in range(0,len(flag)*8,5)]

run(list(array("H", bytes(lut))), 5)
run(list(array("H", bytes(target))), 6)


print(f"if (i == {maxi}) break;")
