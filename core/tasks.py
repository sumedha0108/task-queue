import time

# Central registry of all tasks
TASK_REGISTRY = {}

def register_task(name):
    def decorator(func):
        TASK_REGISTRY[name] = func
        return func
    return decorator


# ─── TASK DEFINITIONS ─────────────────────────

@register_task("send_email")
def send_email(payload):
    print(f"[TASK] Sending email to {payload.get('to')}")
    time.sleep(3)
    return True


@register_task("resize_image")
def resize_image(payload):
    print(f"[TASK] Resizing image {payload.get('filename')}")
    time.sleep(2)
    return True


@register_task("fail_task")
def fail_task(payload):
    print("[TASK] This task will fail")
    raise Exception("Intentional failure")