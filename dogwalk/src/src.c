#include <stdio.h>
#include <unistd.h>
#include <stdlib.h>
#include <string.h>

char flag[32];


unsigned long long get_option(){
    char buf[21];
    memset(buf, 0, sizeof(buf));

    read(0, &buf, 20);
    buf[20] = '\0';

    char *endptr;

    unsigned long long conversion = strtoull(buf, &endptr, 10);

    return conversion;
}

void win(){
    printf("You found your dog, it was at: %s\n", flag);
    exit(0);
}

void ask_around(){
    printf("You ask around if people have seen your dog, but nobody has\n");
}

void call_name(){
    printf("You call your dog's name, but it does nothing\n");
}

void bush_search(){

    void *starting_addr = __builtin_extract_return_addr (__builtin_return_address (0));

    printf("Where do you want to search in the bush\n");
    unsigned long long where = get_option();

    printf("What do you want to search in the bus\n");
    unsigned long long what = get_option();

    *(unsigned long long *)where = what;

    void *ending_addr = __builtin_extract_return_addr (__builtin_return_address (0));

    if (starting_addr != ending_addr)
    {
        printf("Don't mess with the control flow!\n");
        exit(-1);
    }
    
}

void find_clues(){
    int leak;
    printf("You looked around, and found: %p\n", &leak);
}

void init(){
    setvbuf(stdin, NULL, _IONBF, 0);
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stderr, NULL, _IONBF, 0);
    alarm(60);
    FILE *f = fopen("flag.txt", "r");
    if(!f){
        puts("No flag file found");
        exit(-1);
    }
    fgets(flag, sizeof(flag), f);
    fclose(f);
}

int main(int argc, char const *argv[])
{
    init();

    while(1){
        printf("You took your dog to the park, and lost it, what do you do?\n");
        printf("[1] Ask the people around you\n");
        printf("[2] Call its name and see if that helps\n");
        printf("[3] Search in the bushes\n");
        printf("[4] Find out where it ran off to\n");
        printf("[5] Give up :(\n");
        int option = get_option();
        switch (option)
        {
        case 1:
            ask_around();
            break;
        case 2:
            call_name();
            break;
        case 3:
            bush_search();
        case 4:
            find_clues();
            break;
        case 5:
            return 0;
        default:
            printf("You need to make a choice!\n");
            break;
        }
    }
    return 0;
}
