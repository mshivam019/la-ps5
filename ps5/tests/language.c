// The larecomp.ini language, as every service that reports one hands it to the game.
#include "../../runtime/hle.h"
#include "../../runtime/ipc.h"
#include "../../runtime/settings.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

pthread_mutex_t g_klock = PTHREAD_MUTEX_INITIALIZER;
const uint8_t g_user_id[16];
const char *const g_tunic_colours[N_TUNIC_COLOURS] = {"Default"};
const char *const g_heart_colours[N_HEART_COLOURS] = {"Default"};
bool bind_settings_load(const char *key, const char *val) { (void)key; (void)val; return false; }
void bind_settings_save(FILE *f) { (void)f; }
void kernel_signal(KObject *o) { o->signaled = true; }
KEvent *kernel_create_event_pair(uint32_t *w, uint32_t *r) { static KEvent e; *w = *r = 1; return &e; }
KSharedMem *kernel_create_shared_memory(uint64_t n, void (*map)(KSharedMem *), uint32_t *h) { (void)n; (void)map; (void)h; abort(); }
Service *service_new(const char *name, ServiceHandler h, void *state) {
    Service *s = calloc(1, sizeof *s);
    *s = (Service){.name = name, .handler = h, .state = state};
    return s;
}
void ipc_return_object(IpcResp *resp, Service *s) { resp->objects[resp->nobjects++] = s; }

extern const ServiceDef __start_services[], __stop_services[];
static Service *service(const char *name) {
    for (const ServiceDef *d = __start_services; d < __stop_services; d++)
        if (!strcmp(d->name, name)) return service_new(name, d->handler, NULL);
    abort();
}
static IpcResp call(Service *s, IpcReq req) {
    IpcResp resp;
    memset(&resp, 0xAA, sizeof resp);  // (stale bytes must not reach the 8-byte code)
    resp.result = resp.data_size = 0;
    resp.ncopy = resp.nmove = resp.nobjects = 0;
    s->handler(s, &req, &resp);
    assert(resp.result == 0);
    return resp;
}
static bool in_list(Service *set, uint32_t cmd, const uint8_t want[8]) {
    uint8_t codes[32][8];
    IpcReq req = {.cmd = cmd, .nb = 1, .b = {{(uint64_t)(uintptr_t)codes, sizeof codes}}};
    IpcResp r = call(set, req);
    for (int i = 0; i < *(int32_t *)r.data; i++) if (!memcmp(codes[i], want, 8)) return true;
    return false;
}

static const char *path;
static void check(const char *ini, const char *code, uint32_t region) {
    if (ini) {
        FILE *f = fopen(path, "wb");
        assert(f);
        fputs(ini, f);
        fclose(f);
    } else remove(path);
    fflush(NULL);
    pid_t pid = fork();  // (settings_load reads the file once per process)
    if (!pid) {
        settings_load();
        uint8_t want[8] = {0};
        memcpy(want, code, strlen(code));
        IpcReq get = {.cmd = 0};
        Service *functions = call(call(service("appletOE"), get).objects[0], (IpcReq){.cmd = 20}).objects[0];
        IpcResp desired = call(functions, (IpcReq){.cmd = 21});
        assert(desired.data_size == 8 && !memcmp(desired.data, want, 8));
        Service *set = service("set");
        IpcResp current = call(set, get), where = call(set, (IpcReq){.cmd = 4});
        assert(current.data_size == 8 && !memcmp(current.data, want, 8));
        assert(where.data_size == 4 && *(uint32_t *)where.data == region);
        assert(in_list(set, 5, want));
        settings_save();
        char line[64], expected[64];
        snprintf(expected, sizeof expected, "language = %s\n", code);
        FILE *f = fopen(path, "r");
        bool saved = false;
        while (fgets(line, sizeof line, f)) saved |= !strcmp(line, expected);
        assert(saved);
        fclose(f);
        exit(0);
    }
    int status;
    assert(waitpid(pid, &status, 0) == pid);
    if (status) { fprintf(stderr, "FAILED: %s -> %s\n", ini ? ini : "(no file)", code); exit(1); }
}

int main(int argc, char **argv) {
    assert(argc == 2);
    path = argv[1];
    setenv("LARECOMP_SETTINGS", path, 1);
    static const struct { const char *code; uint32_t region; } supported[] = {
        {"en-US", 1}, {"ja", 0}, {"fr", 2}, {"de", 2}, {"it", 2}, {"es", 2}, {"nl", 2}, {"ru", 2},
        {"ko", 4}, {"zh-Hans", 4}, {"zh-Hant", 4}};
    assert(sizeof supported / sizeof *supported == N_LANGUAGES);
    for (int i = 0; i < N_LANGUAGES; i++) {
        char ini[64];
        snprintf(ini, sizeof ini, "volume = 1.00\nlanguage = %s\n", supported[i].code);
        check(ini, supported[i].code, supported[i].region);
    }
    check("language = es\r\nvolume = 1.00\r\n", "es", 2);  // edited on Windows
    check("language=ZH-HANS", "zh-Hans", 4);
    // everything else is the default
    check(NULL, "en-US", 1);
    check("", "en-US", 1);
    check("volume = 1.00\n", "en-US", 1);  // a file from v0.1.0
    static const char *const bad[] = {"", "xx", "e", "ess", "zh-CN", "zh-TW", "pt-BR", "auto", "-1", "5",
        "a-very-long-value-that-is-not-a-language-code-and-does-not-fit-in-eight-bytes"};
    for (size_t i = 0; i < sizeof bad / sizeof *bad; i++) {
        char ini[128];
        snprintf(ini, sizeof ini, "aspect = es\nlanguage = %s\n", bad[i]);
        check(ini, "en-US", 1);
    }
    check("language\n", "en-US", 1);
    puts("language: every service agrees; unknown and empty values are en-US");
}
