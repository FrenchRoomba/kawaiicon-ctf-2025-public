.global _run
.p2align 2
_run:
    ldr x1, =0
    adrp x1, _opers@PAGE
    add x1, x1, _opers@PAGEOFF

    .incbin "bintrace"


    ret
