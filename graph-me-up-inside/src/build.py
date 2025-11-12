import subprocess
from tempfile import NamedTemporaryFile
import random

FLAG = "kawaiicon{graph_theory_is_a_scam_by_big_königsberg_to_sell_more_bridges}".encode('utf-8')
MAX_FLAG_LEN = 128

CMP_TEMPLATE = """
fn_{idx}:
    mov RAX, 255
    xor RBX, RBX
    mov BL, [R9]
    sub RAX, RBX
    shl RAX, 3
    inc R9
    mov RBX, fn_{idx}_0
    add RAX, RBX

    jmp RAX
"""

JMP_TEMPLATE = """
align 8
fn_{idx}_{bv}:
    jmp fn_{target_idx}
"""

EXIT_TEMPLATE = """
align 8
fn_{idx}_255:
    exit {value}
"""

def assemble(asm_file):
    with NamedTemporaryFile() as obj_file:
        subprocess.check_output(['nasm', '-f', 'elf64', '-o', obj_file.name, asm_file.name])
        subprocess.check_output(['ld', '-m', 'elf_x86_64', '-s', '-o', 'graph_me_up_inside', obj_file.name])

if __name__ == "__main__":
    with open('template.asm', 'r') as f:
        template = f.read()

    for i in range(MAX_FLAG_LEN-1):
        template += CMP_TEMPLATE.format(idx=i)

        for j in range(255):
            if i < len(FLAG) and (255-FLAG[i]) == j:
                template += JMP_TEMPLATE.format(idx=i, bv=j, target_idx=i+1)
            else:
                r = i + 1
                while r == i + 1: # we don't want to accidentally have a second correct byte
                    r = random.randint(0, MAX_FLAG_LEN-1)

                template += JMP_TEMPLATE.format(idx=i, bv=j, target_idx=r)

        if i == len(FLAG):
            template += EXIT_TEMPLATE.format(idx=i, value=0)
        else:
            template += EXIT_TEMPLATE.format(idx=i, value=1)

    template += f"""
    align 16
    fn_{MAX_FLAG_LEN-1}:
        exit 1
    """

    with NamedTemporaryFile(mode='w+') as asm_file:
        asm_file.write(template)
        asm_file.flush()

        assemble(asm_file)