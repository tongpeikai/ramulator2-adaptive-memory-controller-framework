from ramulator.components import Component
from ramulator.param import Param

class Adaptive(Component):
    impl = "Adaptive"
    idle_threshold = Param(int, default=64)
