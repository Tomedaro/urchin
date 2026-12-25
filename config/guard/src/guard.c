#define DT_DRV_COMPAT zmk_behavior_urchin_guard

#include <zephyr/device.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/reboot.h>
#include <drivers/behavior.h>
#include <zmk/behavior.h>
#include <zmk/event_manager.h>
#include <zmk/events/layer_state_changed.h>
#include <zmk/events/position_state_changed.h>
#include <zmk/keymap.h>
#include <dt-bindings/zmk/reset.h>
#if IS_ENABLED(CONFIG_RETENTION_BOOT_MODE)
#include <zephyr/retention/bootmode.h>
#endif
#if IS_ENABLED(CONFIG_ZMK_BLE)
#include <zmk/ble.h>
#endif

#if DT_HAS_COMPAT_STATUS_OKAY(DT_DRV_COMPAT)

#define GUARD_LAYER DT_INST_PROP(0, layer) /* The same for every instance. */
#define GUARD_HOLD_MS 800

enum guard_action { GUARD_RESET, GUARD_BOOT, GUARD_CLEAR };
struct guard_config { int action; };

static K_MUTEX_DEFINE(guard_lock);
static struct k_work_delayable guard_work;
static bool armed;
static uint32_t guard_position;
static int64_t deadline;
static enum guard_action action;

/* Called with guard_lock held. A running worker rechecks armed and deadline. */
static void cancel_guard(void) {
    armed = false;
    k_work_cancel_delayable(&guard_work);
}

static void run_guard(struct k_work *work) {
    ARG_UNUSED(work);
    k_mutex_lock(&guard_lock, K_FOREVER);
    if (!armed || !zmk_keymap_layer_active(GUARD_LAYER)) {
        armed = false;
        k_mutex_unlock(&guard_lock);
        return;
    }
    int64_t remaining = deadline - k_uptime_get();
    if (remaining > 0) {
        k_work_reschedule(&guard_work, K_MSEC(remaining));
        k_mutex_unlock(&guard_lock);
        return;
    }
    armed = false;
    switch (action) {
    case GUARD_RESET:
    case GUARD_BOOT:
#if IS_ENABLED(CONFIG_RETENTION_BOOT_MODE)
        if (bootmode_set(action == GUARD_BOOT ? BOOT_MODE_TYPE_BOOTLOADER :
                                               BOOT_MODE_TYPE_NORMAL) == 0) {
            sys_reboot(SYS_REBOOT_WARM);
        }
#else
        sys_reboot(action == GUARD_BOOT ? RST_UF2 : RST_WARM);
#endif
        break;
    case GUARD_CLEAR:
#if IS_ENABLED(CONFIG_ZMK_BLE)
        zmk_ble_clear_bonds();
#endif
        break;
    }
    k_mutex_unlock(&guard_lock);
}

static int guard_pressed(struct zmk_behavior_binding *binding,
                         struct zmk_behavior_binding_event event) {
    const struct device *dev = zmk_behavior_get_binding(binding->behavior_dev);
    const struct guard_config *cfg = dev->config;
    k_mutex_lock(&guard_lock, K_FOREVER);
    if (armed) {
        /* A second guard key is an interruption, not a new arm. */
        cancel_guard();
    } else if (event.layer == GUARD_LAYER && zmk_keymap_layer_active(GUARD_LAYER)) {
        guard_position = event.position;
        action = cfg->action;
        deadline = k_uptime_get() + GUARD_HOLD_MS;
        armed = true;
        k_work_reschedule(&guard_work, K_MSEC(GUARD_HOLD_MS));
    }
    k_mutex_unlock(&guard_lock);
    return ZMK_BEHAVIOR_OPAQUE;
}

static int guard_released(struct zmk_behavior_binding *binding,
                          struct zmk_behavior_binding_event event) {
    ARG_UNUSED(binding);
    k_mutex_lock(&guard_lock, K_FOREVER);
    if (armed && event.position == guard_position) {
        cancel_guard();
    }
    k_mutex_unlock(&guard_lock);
    return ZMK_BEHAVIOR_OPAQUE;
}

static int guard_listener(const zmk_event_t *eh) {
    const struct zmk_position_state_changed *pos = as_zmk_position_state_changed(eh);
    const struct zmk_layer_state_changed *layer = as_zmk_layer_state_changed(eh);
    k_mutex_lock(&guard_lock, K_FOREVER);
    if (armed && ((pos && (pos->position != guard_position || !pos->state)) ||
                  (layer && layer->layer == GUARD_LAYER && !layer->state))) {
        cancel_guard();
    }
    k_mutex_unlock(&guard_lock);
    return ZMK_EV_EVENT_BUBBLE;
}

ZMK_LISTENER(urchin_guard, guard_listener);
ZMK_SUBSCRIPTION(urchin_guard, zmk_position_state_changed);
ZMK_SUBSCRIPTION(urchin_guard, zmk_layer_state_changed);

static int guard_init(const struct device *dev) {
    ARG_UNUSED(dev);
    k_work_init_delayable(&guard_work, run_guard);
    return 0;
}

static const struct behavior_driver_api guard_api = {
    .binding_pressed = guard_pressed,
    .binding_released = guard_released,
};

#define GUARD_INST(n) \
    static const struct guard_config guard_config_##n = { .action = DT_INST_PROP(n, action) }; \
    BEHAVIOR_DT_INST_DEFINE(n, guard_init, NULL, NULL, &guard_config_##n, POST_KERNEL, \
                            CONFIG_KERNEL_INIT_PRIORITY_DEFAULT, &guard_api);
DT_INST_FOREACH_STATUS_OKAY(GUARD_INST)
#endif
