#include <stdio.h>
#include <string.h>
#include "amx.h"

uint8_t flag[64] = {0};

#include "ctrace.h"

uint64_t run();

void setup() {
  AMX_SET();
}

int main(int argc, char **argv) {
  if (argc != 2 || strlen(argv[1]) != 40) {
    printf("not even close\n");
    return 1;
  }
  memcpy(flag, argv[1], 40);

  setup();
  run();

  if(flag[0] != 0) {
    printf("Incorrect.\n");
    return 1;
  } else {
    printf("Correct!\n");
    return 0;
  }
}
