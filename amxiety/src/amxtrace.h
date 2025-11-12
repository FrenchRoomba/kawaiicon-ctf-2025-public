#pragma once
#include <stdint.h>

#define AMX_LDX(gpr)    traceop( 0ull, gpr);
#define AMX_LDY(gpr)    traceop( 1ull, gpr);
#define AMX_STX(gpr)    traceop( 2ull, gpr);
#define AMX_STY(gpr)    traceop( 3ull, gpr);
#define AMX_LDZ(gpr)    traceop( 4ull, gpr);
#define AMX_STZ(gpr)    traceop( 5ull, gpr);
#define AMX_LDZI(gpr)   traceop( 6ull, gpr);
#define AMX_STZI(gpr)   traceop( 7ull, gpr);
#define AMX_EXTRX(gpr)  traceop( 8ull, gpr);
#define AMX_EXTRY(gpr)  traceop( 9ull, gpr);
#define AMX_FMA64(gpr)  traceop(10ull, gpr);
#define AMX_FMS64(gpr)  traceop(11ull, gpr);
#define AMX_FMA32(gpr)  traceop(12ull, gpr);
#define AMX_FMS32(gpr)  traceop(13ull, gpr);
#define AMX_MAC16(gpr)  traceop(14ull, gpr);
#define AMX_FMA16(gpr)  traceop(15ull, gpr);
#define AMX_FMS16(gpr)  traceop(16ull, gpr);
#define AMX_SET()       0;
#define AMX_CLR()       0;
#define AMX_VECINT(gpr) traceop(18ull, gpr);
#define AMX_VECFP(gpr)  traceop(19ull, gpr);
#define AMX_MATINT(gpr) traceop(20ull, gpr);
#define AMX_MATFP(gpr)  traceop(21ull, gpr);
#define AMX_GENLUT(gpr) traceop(22ull, gpr);
