#define _GNU_SOURCE

// The process spawn that tier 2 needs (gcc), for the Rattle port, which has no std::process.
// tfwr_spawn runs ARGS (NUL-terminated strings, back to back, ARGS_LEN bytes in all; the first is
// looked up in PATH) with stdin and stdout on /dev/null, keeps up to ERR_CAP bytes of its stderr in
// ERR (*ERR_LEN of them), and returns its wait status, or -1 if it couldn't start.
#include <fcntl.h>
#include <signal.h>
#include <spawn.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern char **environ;

int tfwr_spawn(const char *args, size_t args_len, char *err, size_t err_cap, size_t *err_len) {
    *err_len = 0;
    size_t n = 0;
    for (size_t i = 0; i < args_len; i++) n += args[i] == 0;
    if (n == 0) return -1;
    char **argv = calloc(n + 1, sizeof(char *));
    if (!argv) return -1;
    size_t k = 0;
    for (size_t i = 0; i < args_len && k < n; k++) {
        argv[k] = (char *)args + i;
        i += strlen(args + i) + 1;
    }
    int pipefd[2];
    if (pipe2(pipefd, O_CLOEXEC) != 0) { free(argv); return -1; }
    posix_spawn_file_actions_t fa;
    posix_spawn_file_actions_init(&fa);
    posix_spawn_file_actions_addopen(&fa, 0, "/dev/null", O_RDONLY, 0);
    posix_spawn_file_actions_addopen(&fa, 1, "/dev/null", O_WRONLY, 0);
    posix_spawn_file_actions_adddup2(&fa, pipefd[1], 2);
    // the child starts with no blocked signals and SIGPIPE back at its default (the runtime ignores it)
    posix_spawnattr_t at;
    posix_spawnattr_init(&at);
    sigset_t none, dfl;
    sigemptyset(&none);
    sigemptyset(&dfl);
    sigaddset(&dfl, SIGPIPE);
    posix_spawnattr_setsigmask(&at, &none);
    posix_spawnattr_setsigdefault(&at, &dfl);
    posix_spawnattr_setflags(&at, POSIX_SPAWN_SETSIGMASK | POSIX_SPAWN_SETSIGDEF);
    pid_t pid;
    int rc = posix_spawnp(&pid, argv[0], &fa, &at, argv, environ);
    posix_spawn_file_actions_destroy(&fa);
    posix_spawnattr_destroy(&at);
    free(argv);
    close(pipefd[1]);
    if (rc != 0) { close(pipefd[0]); return -1; }
    char buf[4096];
    for (;;) {
        ssize_t r = read(pipefd[0], buf, sizeof buf);
        if (r < 0) continue;
        if (r == 0) break;
        size_t take = (size_t)r;
        if (take > err_cap - *err_len) take = err_cap - *err_len;
        memcpy(err + *err_len, buf, take);
        *err_len += take;
    }
    close(pipefd[0]);
    int st;
    while (waitpid(pid, &st, 0) < 0) {}
    return st;
}
