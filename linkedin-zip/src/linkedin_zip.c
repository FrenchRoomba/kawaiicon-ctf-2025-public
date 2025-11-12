#include <time.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>

#define GAME_WIDTH 6
#define GAME_HEIGHT 6
#define NUM_GAMES 4
#define MAX_INPUTS 200
#define TIME_TO_BEAT 3

const char GAMES[NUM_GAMES * GAME_WIDTH * GAME_HEIGHT] = {
    1, 0, 3, 0, 5, 7,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    0, 2, 0, 4, 0, 6,

    7, 0, 0, 0, 0, 0,
    0, 0, 6, 0, 0, 0,
    0, 0, 0, 8, 0, 9,
    0, 0, 0, 3, 0, 2,
    0, 0, 5, 0, 0, 0,
    4, 0, 0, 0, 0, 1,

    7, 0, 0, 0, 0, 5,
    0, 0, 0, 0, 3, 0,
    0, 0, 0, 1, 0, 0,
    0, 0, 2, 0, 0, 0,
    0, 4, 0, 0, 0, 0,
    6, 0, 0, 0, 0, 0,

    0, 6, 0, 0, 0, 7,
    0, 0, 0, 0, 0, 0,
    0, 0, 0, 4, 9, 0,
    5, 0, 3, 0, 0, 0,
    0, 0, 0, 0, 0, 0,
    1, 0, 0, 2, 8, 0,
};

void print_game(const char* game, char* game_state) {
    usleep(100000);

    for (int y = -1; y < GAME_HEIGHT + 1; y++) {
        for (int x = -1; x < GAME_WIDTH + 1; x++) {
            if (x == -1 && y == -1) {
                printf("┌");
                continue;
            }
            
            if (x == -1 && y == GAME_HEIGHT) {
                printf("└");
                continue;
            }

            if (x == GAME_WIDTH && y == -1) {
                printf("┐\n");
                continue;
            }

            if (x == GAME_WIDTH && y == GAME_HEIGHT) {
                printf("┘\n");
                continue;
            }

            if (x == -1) {
                printf("│");
                continue;
            }

            if (x == GAME_WIDTH) {
                printf("│\n");
                continue;
            }

            if (y == -1 || y == GAME_HEIGHT) {
                printf("──");
                continue;
            }

            int index = y * GAME_WIDTH + x;

            if (game_state[index]) {
                printf("▒▒");
            } else if (game[index]) {
                printf(" %d", game[index]);
            } else {
                printf("  ");
            }
        }
    }
}

void print_flag() {
    FILE *fptr = fopen("flag.txt", "r");  
      if (fptr == NULL) {  
        return;
    }

    char ch;
    while ((ch = fgetc(fptr)) != EOF) {
        putchar(ch);
    }

    fclose(fptr);
}

bool valid_move(int x, int y, int prev_x, int prev_y, char* game_state) {
    // out of bounds!
    if (x >= GAME_WIDTH || y >= GAME_HEIGHT) {
        return false;
    }

    // game just started, so no need to check
    if (prev_x < 0 && prev_y < 0) {
        return true;
    }

    // didn't move
    if (prev_x == x && prev_y == y) {
        return false;
    }

    // moved too far vertically
    if (prev_x == x && abs(prev_y - y) > 1) {
        return false;
    }

    // moved too far horizontally
    if (prev_y == y && abs(prev_x - x) > 1) {
        return false;
    }

    // moved diagonally
    if (abs(prev_x - x) > 0 && abs(prev_y - y)) {
        return false;
    }

    // already visited
    int index = y * GAME_WIDTH + x;
    if (game_state[index]) {
        return false;
    }

    return true;
}

bool game_complete(const char* game, char* game_state) {
    for (int i = 0; i < GAME_WIDTH * GAME_HEIGHT; i++) {
        if (!game_state[i]) {
            return false;
        }
    }
    
    return true;
}

void setup() {
    setbuf(stdout,(char *)0x0);
    setbuf(stdin,(char *)0x0);
    setbuf(stderr,(char *)0x0);
    alarm(60);
    srand(time(NULL));
}

void check_time(long *start_time) {
    if (*start_time == 0) {
        printf("Something is wrong with your clock! We can't get a daily game. Please fix this and try again.\n");
        exit(1);
    }
}

void main() {
    setup();

    char game_state[GAME_WIDTH * GAME_HEIGHT] = {0};
    long start_time = time(NULL);
    long end_time = 0;
    const char *game = &GAMES[(random() % NUM_GAMES) * GAME_WIDTH * GAME_HEIGHT];

    check_time(&start_time);

    printf("Welcome to Zip! A game about completing the path.\nMake sure to connect the numbers in order, filling out the entire grid.\nThe top time of the day is %d seconds.\nBeat this score to get a flag\n\n", TIME_TO_BEAT);

    print_game(game, game_state);

    int prev_x = -1;
    int prev_y = -1;
    bool game_won = false;
    char next_needed = 1;

    for (int i = 0; i < MAX_INPUTS; i++) {
        printf("Next move: ");

        int x = 0;
        int y = 0;
        
        if (scanf("%d %d", &x, &y) != 2) {
            printf("Invalid input\n");
            return;
        }

        if (!valid_move(x, y, prev_x, prev_y, game_state)) {
            printf("Invalid move!\n");
            return;
        }

        int index = y * GAME_WIDTH + x;
        game_state[index] = 1;

        if (game[index] > 0) {
            if (game[index] != next_needed) {
                printf("Invalid move!\n");
                return;
            } else {
                next_needed += 1;
            }
        }

        if (game_complete(game, game_state)) {
            game_won = true;
            break;
        }

        print_game(game, game_state);

        prev_x = x;
        prev_y = y;
    }

    if (!game_won) {
        printf("Better luck tomorrow\n");
        return;
    }

    end_time = time(NULL);

    printf("Congratulations! You completed the puzzle in %ld seconds!\n", end_time - start_time);

    if (end_time - start_time < TIME_TO_BEAT) {
        printf("New best time! Have a flag:\n");
        print_flag();
    }
}