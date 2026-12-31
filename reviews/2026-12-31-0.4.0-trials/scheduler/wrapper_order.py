"""Which of two wrappers stands outside of the other: that of the plugin registered first, as pytest-waves, or that of a later one.

A wrapper of pytest-waves that looked at what `pytest_xdist_make_scheduler` gives would see another plugin's scheduler only from outside.
Usage: python wrapper_order.py   (with pluggy)
"""
import itertools

import pluggy

spec, impl = pluggy.HookspecMarker("trial"), pluggy.HookimplMarker("trial")


class Spec:
    @spec(firstresult=True)
    def make(self): ...


def wrapper(name, **options):
    class Plugin:
        @impl(wrapper=True, **options)
        def make(self):
            order.append(name)
            return (yield)

    return Plugin()


print("pluggy", pluggy.__version__)
for first, later in itertools.product([{}, {"tryfirst": True}], repeat=2):
    order = []
    manager = pluggy.PluginManager("trial")
    manager.add_hookspecs(Spec)
    manager.register(wrapper("the first", **first))
    manager.register(wrapper("the later one", **later))
    manager.hook.make()
    print(f"the first {'tryfirst' if first else 'plain'}, the later one {'tryfirst' if later else 'plain'}: {order[0]} stands outside")
