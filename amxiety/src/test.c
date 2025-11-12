#include <stdio.h>
#include <string.h>
#include "amx.h"

uint8_t flag[64] = {0};
uint8_t out[64] = {0};
uint8_t lut[64] = {106, 191, 78, 89, 56, 115, 144, 230, 31, 205, 212, 130, 31, 134, 47, 223, 88, 58, 186, 48, 243, 246, 52, 141, 222, 114, 56, 30, 224, 47, 45, 78, 247, 58, 193, 92, 186, 170, 171, 129, 72, 0, 174, 168, 10, 196, 225, 81, 153, 11, 13, 181, 72, 64, 82, 89, 146, 101, 64, 133, 148, 226, 2, 207};

// galf{oSz9MKeSmbzFQyOjuAd9tJDhqEzxNddiqz}
uint8_t target[64] = {0xe6, 0x82, 0xde, 0xde, 0x90, 0x30, 0x86, 0xdf, 0xdf, 0x1e, 0xf3, 0xf3, 0x8d, 0xe0, 0xf3, 0xcd, 0x82, 0xd4, 0x72, 0x90, 0xf6, 0x34, 0xcd, 0x1f, 0x38, 0x30, 0x3a, 0x4e, 0xf6, 0xe0, 0x2f, 0xcd, 0xd4, 0x82, 0x2f, 0x4e, 0x38, 0xba, 0x73, 0xe6, 0xf3, 0x30, 0xba, 0x1f, 0x38, 0xf3, 0x73, 0x2f, 0x73, 0xba, 0x2d, 0x58, 0xe6, 0xe6, 0x3a, 0x1f, 0x38, 0x82, 0x38, 0x4e, 0xe6, 0x2f, 0xf6, 0xdf};
uint8_t guess[64] = {0xe6, 0x82, 0xde, 0xde, 0x90, 0x30, 0x86, 0xdf, 0xdf, 0x1e, 0xf3, 0xf3, 0x8d, 0xe0, 0xf3, 0xcd, 0x82, 0xd4, 0x72, 0x90, 0xf6, 0x34, 0xcd, 0x1f, 0x38, 0x30, 0x3a, 0x4e, 0xf6, 0xe0, 0x2f, 0xcd, 0xd4, 0x82, 0x2f, 0x4e, 0x38, 0xba, 0x73, 0xe6, 0xf3, 0x30, 0xba, 0x1f, 0x38, 0xf3, 0x73, 0x2f, 0x73, 0xba, 0x2d, 0x58, 0xe6, 0xe6, 0x3a, 0x1f, 0x38, 0x82, 0x38, 0x4e, 0xe6, 0x2f, 0xf6, 0xdf};

uint8_t ff_const[64] = {0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01, 0x00, 0x01};

void dump() {
  uint64_t reg = 0;
  for (reg = 0; reg < 8; reg++) {
    AMX_STX((reg << 56) | ((uint64_t) &out ) & 0x0FFFFFFFFFFFFFFF);
    printf("X%02lld: ", reg);
    for (int i = 0; i < 64; i++) {
        printf("%02x", out[i]);
    }
    printf("\n");
  }

  printf("\n");
  for (reg = 0; reg < 8; reg++) {
    AMX_STY((reg << 56) | ((uint64_t) &out ) & 0x0FFFFFFFFFFFFFFF);
    printf("Y%02lld: ", reg);
    for (int i = 0; i < 64; i++) {
        printf("%02x", out[i]);
    }
    printf("\n");
  }
  printf("\n");

  for (reg = 0; reg < 64; reg++) {
    AMX_STZ((reg << 56) | ((uint64_t) &out ) & 0x0FFFFFFFFFFFFFFF);
    printf("Z%02lld: ", reg);
    for (int i = 0; i < 64; i++) {
        printf("%02x", out[i]);
    }
    printf("\n");
  }
  printf("\n");
}

void dump_lfsr() {
  AMX_STY(((uint64_t) &out ) & 0x0FFFFFFFFFFFFFFF);
  for (int i = 0; i < 32; i++) {
    printf("%d", out[i*2]);
  }
  printf("\n");
}

void zeroz() {
  AMX_VECINT((8ull << 58) |  (4ull << 47) | (9ull << 42));
}

void step_lfsr() {
  zeroz();

  // add selected lanes
  // 32bit:
  /* AMX_VECINT((2ull << 47) | (1ull << 38) | (00ull << 32)); */
  /* AMX_VECINT((2ull << 47) | (1ull << 38) | (10ull << 32)); */
  /* AMX_VECINT((2ull << 47) | (1ull << 38) | (30ull << 32)); */
  /* AMX_VECINT((2ull << 47) | (1ull << 38) | (31ull << 32)); */

  // 16bit:
  AMX_VECINT((2ull << 47) | (1ull << 38) | (16ull << 32));
  AMX_VECINT((2ull << 47) | (1ull << 38) | (18ull << 32));
  AMX_VECINT((2ull << 47) | (1ull << 38) | (19ull << 32));
  AMX_VECINT((2ull << 47) | (1ull << 38) | (21ull << 32));

  AMX_VECINT((8ull << 58) |  (4ull << 47) | (9ull << 42) | (2ull << 38) | (62ull << 32)); // zero all but last element
  AMX_EXTRX((1ull << 26) | (1ull << 10) | (64ull << 0)); // Z0 -> Y1

  zeroz();

  AMX_VECINT((0ull << 47) | (448 << 10) | (64 << 0)); // multiply by 8000
  AMX_VECINT((15ull << 58) |  (4ull << 47)); // rsh 15 (can't use fused mul+rsh since that keeps the extra bits)

  AMX_VECINT((2ull << 47) | (2ull << 38) | (31ull << 32) | (2ull << 0)); // copy n-1 lanes from index 1
  AMX_EXTRX((1ull << 26) | (1ull << 10) | (0ull << 0)); // Z0 -> Y0
}

void capture(uint64_t bit, uint64_t shuf, uint64_t xreg, uint64_t side) {
  zeroz();
  /* printf("%llu %llu %llu %llu", bit); */
  AMX_VECINT((2ull << 47) | (0ull << 38) | (5ull << 32) | ((xreg*64) << 10));
  AMX_VECINT(((15-bit) << 58) | (0ull << 47) | ((side ? 3ull : 2ull) << 38) | (16ull << 32) | (shuf << 27) | (448ull << 10) | (0ull << 0)); //2ull/3ull in bit 38 for left/right respectively
  AMX_EXTRX((1ull << 26) | (0ull << 10) | ((xreg*64) << 0)); // -> Y0
}

void lfsr() {
  // prereq: X0 must be 0
  //         Y1 must be 0
  //         utilises X7=0x8000
  // Y0 stores result

  // sythesize LFSR init val of [0000, 0000, ...., 0001] -> Y0
  zeroz();
  AMX_VECINT((15ull << 58) | (2ull << 47) | (3ull << 38) | (1ull << 32) | (448ull << 10) | (64ull << 0));
  AMX_EXTRX((1ull << 26) | (1ull << 10) | (0ull << 0)); // -> Y0

  for (int i=0; 1; i++) {
    step_lfsr();

    if (i == 59) capture(14, 3, 5, 0);
    if (i == 211) capture(6, 2, 5, 0);
    if (i == 229) capture(10, 2, 5, 0);
    if (i == 1036) capture(12, 1, 5, 1);
    if (i == 2888) capture(6, 0, 5, 1);
    if (i == 3070) capture(10, 1, 5, 1);
    if (i == 3634) capture(2, 3, 5, 1);
    if (i == 4232) capture(7, 2, 5, 0);
    if (i == 5094) capture(5, 2, 5, 1);
    if (i == 5958) capture(2, 0, 5, 0);
    if (i == 7076) capture(15, 3, 5, 1);
    if (i == 8047) capture(12, 2, 5, 0);
    if (i == 8952) capture(13, 0, 5, 0);
    if (i == 9075) capture(11, 2, 5, 1);
    if (i == 9469) capture(0, 2, 5, 0);
    if (i == 9520) capture(11, 3, 5, 0);
    if (i == 9676) capture(9, 0, 5, 1);
    if (i == 10713) capture(5, 3, 5, 0);
    if (i == 12721) capture(8, 0, 5, 0);
    if (i == 16610) capture(3, 3, 5, 1);
    if (i == 17042) capture(3, 2, 5, 0);
    if (i == 17384) capture(13, 3, 5, 1);
    if (i == 20656) capture(8, 0, 5, 1);
    if (i == 20775) capture(9, 3, 5, 0);
    if (i == 24176) capture(15, 2, 5, 0);
    if (i == 29542) capture(1, 2, 5, 0);
    if (i == 35276) capture(7, 2, 5, 1);
    if (i == 35692) capture(14, 0, 5, 1);
    if (i == 37249) capture(1, 3, 5, 1);
    if (i == 38799) capture(4, 3, 5, 0);
    if (i == 39532) capture(0, 3, 5, 1);
    if (i == 51549) capture(4, 0, 5, 1);
    if (i == 195) capture(6, 1, 6, 0);
    if (i == 1003) capture(2, 2, 6, 0);
    if (i == 1359) capture(13, 2, 6, 0);
    if (i == 2440) capture(3, 2, 6, 1);
    if (i == 2871) capture(9, 2, 6, 0);
    if (i == 3063) capture(6, 3, 6, 1);
    if (i == 3177) capture(0, 1, 6, 1);
    if (i == 4046) capture(10, 2, 6, 0);
    if (i == 4052) capture(5, 0, 6, 1);
    if (i == 5182) capture(5, 3, 6, 0);
    if (i == 6033) capture(7, 0, 6, 1);
    if (i == 6746) capture(10, 2, 6, 1);
    if (i == 7586) capture(8, 0, 6, 0);
    if (i == 9036) capture(11, 2, 6, 1);
    if (i == 10088) capture(12, 0, 6, 0);
    if (i == 12014) capture(1, 3, 6, 1);
    if (i == 13089) capture(2, 2, 6, 1);
    if (i == 13103) capture(15, 2, 6, 0);
    if (i == 13357) capture(8, 2, 6, 1);
    if (i == 13637) capture(14, 0, 6, 0);
    if (i == 16633) capture(0, 3, 6, 0);
    if (i == 19099) capture(4, 0, 6, 1);
    if (i == 20638) capture(13, 3, 6, 1);
    if (i == 22110) capture(11, 3, 6, 0);
    if (i == 25111) capture(7, 2, 6, 0);
    if (i == 27060) capture(9, 3, 6, 1);
    if (i == 27294) capture(14, 0, 6, 1);
    if (i == 29012) capture(4, 3, 6, 0);
    if (i == 29930) capture(1, 2, 6, 0);
    if (i == 32187) capture(3, 2, 6, 0);
    if (i == 42709) capture(12, 2, 6, 1);
    if (i == 44390) capture(15, 3, 6, 1);

    if (i == 65500) {
      break;
    }

    /* dump_lfsr(); */
  }
}

int main(int argc, char **argv) {
  if (argc != 2 || strlen(argv[1]) != 40) {
    printf("not even close\n");
    return 1;
  }
  memcpy(flag, argv[1], 40);

  AMX_SET();

  // synthesize 0x8000, save to X7
  AMX_GENLUT((4ull << 53) | (1ull << 25));
  AMX_VECINT(               (2ull << 47) | (1ull << 38) | (0ull << 32)); // broadcast ffff
  AMX_VECINT((1ull << 58) | (3ull << 47) | (1ull << 38) | (0ull << 32)); //  subtract 7fff
  AMX_EXTRX((448ull << 10));

  /* lfsr(); */

  /* AMX_EXTRY((1ull << 27) | (0ull << 26) | (5ull << 20) | (0ull << 6)); // lut from X6 -> Y0 */
  /* AMX_EXTRY((1ull << 27) | (0ull << 26) | (6ull << 20) | (1ull << 6)); // target from X5 -> Y1 */

  AMX_LDY(0ull << 56 | ((uint64_t) &lut)    & 0x0FFFFFFFFFFFFFFF);
  AMX_LDY(1ull << 56 | ((uint64_t) &target) & 0x0FFFFFFFFFFFFFFF); // target -> Y1

  AMX_LDX(0ull << 56 | ((uint64_t) &flag)   & 0x0FFFFFFFFFFFFFFF);

  for (int i = 0; i < 70000; i++) {
    AMX_LDY(1ull << 56 | ((uint64_t) &target) & 0x0FFFFFFFFFFFFFFF); // target -> Y1
    /* AMX_GENLUT((1ull << 59) | (15ull << 53) | (1ull << 26)); // lut(flag) -> Z0 */
    guess[62] = i & 0xFF;
    guess[63] = (i & 0xFF00) >> 8;

    AMX_LDY(0ull << 56 | ((uint64_t) &guess)    & 0x0FFFFFFFFFFFFFFF);
    zeroz();
    AMX_VECINT((2ull << 47) | (4ull << 32) | (0ull << 0)); // Z0 + Y0 -> Z0

    AMX_VECINT((3ull << 47) | (4ull << 32) | (64ull << 0)); // lut(flag) - target -> Z0

    AMX_LDX(1ull << 56 | ((uint64_t) &ff_const) & 0x0FFFFFFFFFFFFFFF); // 0xFFFFFFF -> X1
    AMX_EXTRX((1ull << 26) | (1ull << 10) | (64ull << 0)); // Z0 -> Y1

    AMX_VECINT((3ull << 47) | (4ull << 32) | (64ull << 0)); // Z0 - Y1 -> Z0 (to zero it)

    for (uint64_t lane = 0; lane < 64; lane++) {
      AMX_VECINT((0ull << 47) | (13ull << 42) | (1ull << 38) | (lane << 32) | (64ull << 10) | (64ull << 0)); // lut(flag) - target -> Z0
      AMX_VECINT((4ull << 47) | (10ull << 42) | (1ull << 30)); // lut(flag) - target -> Z0
    }

    AMX_STZ(((uint64_t) &out ) & 0x0FFFFFFFFFFFFFFF);

    int correct = 1;
    for (int i = 0; i < 64; i++) {
      if(out[i] != 0) {
        correct = 0;
      }
    }

    if (correct) {
      printf("Correct! %x\n", i);
    } else {
      /* printf("Incorrect! %d\n", i); */
    }
  }
}
