import uasyncio as asyncio
from machine import ADC, Pin
from micropython import const

try:
	from typing import TYPE_CHECKING
except ImportError:
	TYPE_CHECKING = False

if TYPE_CHECKING:
	from typing import Callable


class ADCchannel:
	def __init__(self, pin: Pin) -> None:
		self._pin: Pin = pin
		self._trigger: int = 0
		self._adc: ADC = ADC(pin)
		self._prev_val: int = 0
		self._last_val: int = 0

	def read(self) -> int:
		self._prev_val = self._last_val
		self._last_val = self._adc.read_u16()
		return self._last_val

	@property
	def trigger(self) -> int:
		return self._trigger

	def set_trigger(self, value: int) -> None:
		self._trigger = value

	@property
	def is_triggered(self) -> bool:
		return self.read() < self._trigger  # True if below threshold distance


class Sensors:
	# Flags for digital sensors
	LEFT_TRIGGERED: int = const(0b01)
	RIGHT_TRIGGERED: int = const(0b10)

	def __init__(
		self, ds0: Pin, ds1: Pin, as0: Pin, as1: Pin, as2: Pin, isr
	) -> None:
		self.ds0: Pin = ds0
		self.ds1: Pin = ds1
		self._as0: ADCchannel = ADCchannel(as0)
		self._as1: ADCchannel = ADCchannel(as1)
		self._as2: ADCchannel = ADCchannel(as2)
		self._adcs: list[ADCchannel] = [self._as0, self._as1, self._as2]
		self._register: int = 0
		self._isr: Callable = isr
		# The proximity sensors I'm using are active low, but their signals are
		# being buffered by a 74LVC14 inverter, therefore they are effectively
		# active high
		self.ds0.irq(trigger=Pin.IRQ_RISING, handler=self._isr)
		self.ds1.irq(trigger=Pin.IRQ_RISING, handler=self._isr)
		self.action_done = asyncio.Event()
		self.action_done.set()  # idle at startup

	def add_trigger_flag(self, flag: int) -> None:
		"""
		Atomic-safe trigger flag setter for use inside ISRs.
		"""
		self._register |= flag

	def read_and_clear_flag_register(self) -> int:
		"""
		Atomically clear and return the current register flags.
		"""
		val: int = self._register
		self._register = 0
		return val

	def is_analogue_triggered(self, channel: int) -> bool:
		return self._adcs[channel].is_triggered

	def read_analogue(self, channel: int) -> int:
		return self._adcs[channel].read()

	def analogue_trigger(self, channel: int) -> int:
		return self._adcs[channel].trigger

	def set_analogue_trigger(self, channel: int, value: int) -> None:
		self._adcs[channel].set_trigger(value)
