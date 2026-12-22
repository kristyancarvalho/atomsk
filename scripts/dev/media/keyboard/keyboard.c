#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
#include <wayland-client.h>
#include <xkbcommon/xkbcommon.h>
#include "virtual-keyboard-unstable-v1-client-protocol.h"

static struct wl_seat *seat;
static struct zwp_virtual_keyboard_manager_v1 *manager;
static struct xkb_keymap *keymap;
static struct zwp_virtual_keyboard_v1 *keyboard;

static void global(void *data, struct wl_registry *registry, uint32_t name, const char *interface, uint32_t version) {
    (void)data;
    (void)version;
    if (!strcmp(interface, wl_seat_interface.name) && !seat) {
        seat = wl_registry_bind(registry, name, &wl_seat_interface, 1);
    } else if (!strcmp(interface, zwp_virtual_keyboard_manager_v1_interface.name)) {
        manager = wl_registry_bind(registry, name, &zwp_virtual_keyboard_manager_v1_interface, 1);
    }
}

static void global_remove(void *data, struct wl_registry *registry, uint32_t name) {
    (void)data;
    (void)registry;
    (void)name;
}

static const struct wl_registry_listener listener = { global, global_remove };

static uint32_t now(void) {
    struct timespec value;
    clock_gettime(CLOCK_MONOTONIC, &value);
    return (uint32_t)(value.tv_sec * 1000 + value.tv_nsec / 1000000);
}

static int find_key(xkb_keysym_t symbol, int *level, xkb_keycode_t *code) {
    for (xkb_keycode_t key = xkb_keymap_min_keycode(keymap); key <= xkb_keymap_max_keycode(keymap); key++) {
        xkb_level_index_t levels = xkb_keymap_num_levels_for_key(keymap, key, 0);
        for (xkb_level_index_t index = 0; index < levels && index < 2; index++) {
            const xkb_keysym_t *symbols;
            int count = xkb_keymap_key_get_syms_by_level(keymap, key, 0, index, &symbols);
            if (count == 1 && symbols[0] == symbol) {
                *level = (int)index;
                *code = key;
                return 1;
            }
        }
    }
    return 0;
}

static void press(xkb_keycode_t code, int shift, unsigned pause) {
    if (shift) zwp_virtual_keyboard_v1_modifiers(keyboard, 1, 0, 0, 0);
    zwp_virtual_keyboard_v1_key(keyboard, now(), code - 8, WL_KEYBOARD_KEY_STATE_PRESSED);
    zwp_virtual_keyboard_v1_key(keyboard, now(), code - 8, WL_KEYBOARD_KEY_STATE_RELEASED);
    if (shift) zwp_virtual_keyboard_v1_modifiers(keyboard, 0, 0, 0, 0);
}

static void send_symbol(xkb_keysym_t symbol, unsigned pause) {
    int level;
    xkb_keycode_t code;
    if (find_key(symbol, &level, &code)) press(code, level == 1, pause);
}

int main(int argc, char **argv) {
    unsigned pause = argc > 1 ? (unsigned)atoi(argv[1]) : 80;
    struct wl_display *display = wl_display_connect(NULL);
    if (!display) {
        fprintf(stderr, "cannot connect to the Wayland display\n");
        return 1;
    }
    struct wl_registry *registry = wl_display_get_registry(display);
    wl_registry_add_listener(registry, &listener, NULL);
    wl_display_roundtrip(display);
    if (!manager || !seat) {
        fprintf(stderr, "the compositor has no virtual keyboard support\n");
        return 1;
    }
    struct xkb_context *context = xkb_context_new(XKB_CONTEXT_NO_FLAGS);
    struct xkb_rule_names names = { .layout = "us" };
    keymap = xkb_keymap_new_from_names(context, &names, XKB_KEYMAP_COMPILE_NO_FLAGS);
    char *text = xkb_keymap_get_as_string(keymap, XKB_KEYMAP_FORMAT_TEXT_V1);
    size_t size = strlen(text) + 1;
    int fd = memfd_create("keymap", 0);
    ftruncate(fd, (off_t)size);
    void *map = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    memcpy(map, text, size);
    munmap(map, size);
    keyboard = zwp_virtual_keyboard_manager_v1_create_virtual_keyboard(manager, seat);
    zwp_virtual_keyboard_v1_keymap(keyboard, 1, fd, (uint32_t)size);
    wl_display_roundtrip(display);
    char line[512];
    while (fgets(line, sizeof line, stdin)) {
        size_t length = strlen(line);
        while (length && (line[length - 1] == '\n' || line[length - 1] == '\r')) line[--length] = 0;
        if (!strncmp(line, "type ", 5)) {
            const char *cursor = line + 5;
            while (*cursor) {
                send_symbol(xkb_utf32_to_keysym((unsigned char)*cursor), pause);
                wl_display_flush(display);
                usleep(pause * 1000);
                cursor++;
            }
        } else if (!strncmp(line, "key ", 4)) {
            xkb_keysym_t symbol = xkb_keysym_from_name(line + 4, XKB_KEYSYM_NO_FLAGS);
            if (symbol != XKB_KEY_NoSymbol) send_symbol(symbol, pause);
        } else if (!strncmp(line, "quit", 4)) {
            break;
        }
        wl_display_flush(display);
    }
    wl_display_roundtrip(display);
    zwp_virtual_keyboard_v1_destroy(keyboard);
    wl_display_disconnect(display);
    return 0;
}
