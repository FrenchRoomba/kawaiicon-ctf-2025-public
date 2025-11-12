%define STDIN 0
%define STDOUT 1
%define MAX_FLAG_LEN 128

%macro read 3
    mov RAX, 0
    mov RDI, %1 ; unsigned int fd
    mov RSI, %2 ; char *buf
    mov RDX, %3 ; size_t count
    syscall
%endmacro

%macro write 3
    mov RAX, 0x1
    mov RDI, %1
    mov RSI, %2
    mov RDX, %3
    syscall
%endmacro

%macro exit 1
    mov RAX, 0x3c
    mov RDI, %1
    syscall
%endmacro

section .data

msg: db "gimme the flag and hit enter: "
msg_len equ $ - msg

section .text

global _start

_start:
    push RBP
    sub RSP, MAX_FLAG_LEN

    ; print message
    write STDOUT, msg, msg_len

    ; zero buffer
    xor RAX, RAX
    mov RCX, 16
    mov RDI, RSP
.zero_loop:
    stosq
    loop .zero_loop

    ; get user input and store at RSP
    read STDIN, RSP, MAX_FLAG_LEN
    mov R8, RAX

    ; zero the last character
    mov [RSP+R8-1], 0
    mov R9, RSP

    ; add RSP, MAX_FLAG_LEN
    ; pop RBP
    ; exit 0
    jmp fn_0
