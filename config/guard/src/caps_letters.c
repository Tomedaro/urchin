/* Caps-word for a layout whose letters also sit on punctuation keys. ZMK's own shifts A-Z alone,
 * and ends at anything else. */
#define DT_DRV_COMPAT zmk_behavior_caps_letters

#include <zephyr/device.h>
#include <drivers/behavior.h>
#include <zmk/behavior.h>
#include <zmk/event_manager.h>
#include <zmk/events/keycode_state_changed.h>
#include <zmk/keys.h>
#include <dt-bindings/zmk/hid_usage_pages.h>
#include <dt-bindings/zmk/keys.h>
#include <dt-bindings/zmk/modifiers.h>

#if DT_HAS_COMPAT_STATUS_OKAY(DT_DRV_COMPAT)

#define SHIFTS (MOD_LSFT | MOD_RSFT)

/* One instance: only one layer of the keymap needs it. */
static const uint32_t letters[] = DT_INST_PROP(0, letters);
static const uint32_t others[] = DT_INST_PROP(0, continue_list);
static bool active;

static bool listed(const uint32_t *keys, size_t count, const struct zmk_keycode_state_changed *ev) {
    for (size_t i = 0; i < count; i++) {
        if (ZMK_HID_USAGE_PAGE(keys[i]) == ev->usage_page &&
            ZMK_HID_USAGE_ID(keys[i]) == ev->keycode &&
            (SELECT_MODS(keys[i]) & ~SHIFTS) == (ev->implicit_modifiers & ~SHIFTS)) {
            return true;
        }
    }
    return false;
}

static int caps_letters_listener(const zmk_event_t *eh) {
    struct zmk_keycode_state_changed *ev = as_zmk_keycode_state_changed(eh);
    if (!active || ev == NULL || !ev->state || is_mod(ev->usage_page, ev->keycode)) {
        return ZMK_EV_EVENT_BUBBLE;
    }
    if (ev->usage_page == HID_USAGE_KEY) {
        if ((ev->keycode >= HID_USAGE_KEY_KEYBOARD_A && ev->keycode <= HID_USAGE_KEY_KEYBOARD_Z) ||
            listed(letters, ARRAY_SIZE(letters), ev)) {
            ev->implicit_modifiers |= MOD_LSFT;
            return ZMK_EV_EVENT_BUBBLE;
        }
        bool digit = ev->keycode >= HID_USAGE_KEY_KEYBOARD_1_AND_EXCLAMATION &&
                     ev->keycode <= HID_USAGE_KEY_KEYBOARD_0_AND_RIGHT_PARENTHESIS &&
                     ev->implicit_modifiers == 0;
        if (digit || listed(others, ARRAY_SIZE(others), ev)) {
            return ZMK_EV_EVENT_BUBBLE;
        }
    }
    active = false;
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(behavior_caps_letters, caps_letters_listener);
ZMK_SUBSCRIPTION(behavior_caps_letters, zmk_keycode_state_changed);

static int caps_letters_pressed(struct zmk_behavior_binding *binding,
                                struct zmk_behavior_binding_event event) {
    active = !active;
    return ZMK_BEHAVIOR_OPAQUE;
}

static int caps_letters_released(struct zmk_behavior_binding *binding,
                                 struct zmk_behavior_binding_event event) {
    return ZMK_BEHAVIOR_OPAQUE;
}

static const struct behavior_driver_api caps_letters_api = {
    .binding_pressed = caps_letters_pressed,
    .binding_released = caps_letters_released,
};

BEHAVIOR_DT_INST_DEFINE(0, NULL, NULL, NULL, NULL, POST_KERNEL,
                        CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &caps_letters_api);
#endif
