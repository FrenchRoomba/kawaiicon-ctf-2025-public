#include <sqlite3.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <asm/unistd.h>
extern char **environ;
void insert(sqlite3 *db, char *logline) {
	char *query;
	struct {char line[2048]; char **querypp;} s;
	s.querypp=&query;
	strncpy(s.line, logline, 2048);
	asprintf(s.querypp, "INSERT INTO logs (entry) VALUES ('%s')", s.line);
	char *err;
	sqlite3_exec(db, query, NULL, NULL, &err);
}

void win() {
	ssize_t ret;
	char *binsh = "/bin/sh";
	char *argv[] = {binsh, NULL};
	asm volatile
		(
		 "syscall"
		 : "=a" (ret)
		 //                  EDI      RSI       RDX
		 : "0"(__NR_execve), "D"(binsh), "S"(argv), "d"(environ)
		 : "rcx", "r11", "memory"
		);

}

static void read64(sqlite3_context *context, int argc, sqlite3_value **argv) {
	int64_t *pointer = (int64_t *) sqlite3_value_int64(argv[0]);
	int64_t result = *pointer;
	sqlite3_result_int64(context, result);
}

static void write64(sqlite3_context *context, int argc, sqlite3_value **argv) {
	int64_t *pointer = (int64_t *) sqlite3_value_int64(argv[0]);
	int64_t value = sqlite3_value_int64(argv[1]);
	*pointer = value;
	sqlite3_result_null(context);
}

int main(int argc, char *argv[]) {
	sqlite3 *db;
	setbuf(stdout,(char *)0x0);
	setbuf(stdin,(char *)0x0);
	setbuf(stderr,(char *)0x0);

	unlink("logs.db");
	sqlite3_open("logs.db", &db);
	sqlite3_create_function(db, "read64", 1, SQLITE_UTF8, NULL, &read64, NULL, NULL);
	sqlite3_create_function(db, "write64", 2, SQLITE_UTF8, NULL, &write64, NULL, NULL);
	sqlite3_exec(db, "CREATE TABLE IF NOT EXISTS logs (entry TEXT)", NULL, NULL, NULL);
	char line[4096];
	int count = 0;
	while (fgets(line, 4096, stdin) != NULL) {
		insert(db, line);
		count++;
	}
	printf("%d entries logged. Goodbye.\n", count);
	sqlite3_close(db);
	return 0;
}
