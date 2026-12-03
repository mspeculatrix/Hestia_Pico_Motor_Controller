import rp2
from machine import Pin


@rp2.asm_pio()
def rising_edge_counter() -> None:
	# Start with X = 0 (initialized via sm.exec("set(x, 0)"))

	label('loop')  # type: ignore[reportUndefinedVariable] # noqa: F821
	# Wait for pin low so the next transition is a rising edge
	wait(0, pin, 0)  # type: ignore[reportUndefinedVariable] # noqa: F821
	# Detect rising edge (low -> high)
	wait(1, pin, 0)  # type: ignore[reportUndefinedVariable] # noqa: F821
	# Decrement X (wraps from 0 to 0xFFFFFFFF)
	jmp(x_dec, 'loop')  # type: ignore[reportUndefinedVariable] # noqa: F821
	jmp('loop')  # type: ignore[reportUndefinedVariable] # noqa: F821


class MotionCounters:
	def __init__(
		self,
		a1_pin: int = 15,
		a2_pin: int = 14,
		b1_pin: int = 13,
		b2_pin: int = 12,
		pull: int | None = None,
	) -> None:
		# Currently, we're only using Signal 1 on each channel. But here we'll
		# configure secondary pins so they are ready if/when we add Signal 2
		self._a2 = Pin(a2_pin, Pin.IN, pull)  # type: ignore
		self._b2 = Pin(b2_pin, Pin.IN, pull)  # type: ignore

		p_a1 = Pin(a1_pin, Pin.IN, pull)  # type: ignore
		p_b1 = Pin(b1_pin, Pin.IN, pull)  # type: ignore

		# Use state machine 0 on PIO0 for Motor A sig 1, and SM 1 on PIO0 for
		# Motor B sig 1
		self._sm_a = rp2.StateMachine(0, rising_edge_counter, in_base=p_a1)
		self._sm_b = rp2.StateMachine(1, rising_edge_counter, in_base=p_b1)

		self.zero()
		self._sm_a.active(1)
		self._sm_b.active(1)

		self._stored_count_a: int = 0
		self._stored_count_b: int = 0

	@staticmethod
	def _read_sm_count(sm: rp2.StateMachine) -> int:
		# Clear any stale FIFO items, copy X into ISR, push to RX FIFO, and read
		while sm.rx_fifo():
			sm.get()
		sm.exec('in_(x, 32)')
		sm.exec('push()')
		raw = sm.get()
		# X is decremented from 0, so unsigned 32-bit two's complement gives
		# positive count
		return (-raw) & 0xFFFFFFFF

	def counts(self) -> tuple[int, int]:
		"""
		Return (count_a, count_b) rising edges since last zero().
		"""
		return self._read_sm_count(self._sm_a), self._read_sm_count(self._sm_b)

	def difference(self) -> int:
		"""
		Return signed difference (count_a - count_b).
		"""
		a, b = self.counts()
		return a - b

	def save_counts(self) -> None:
		self._stored_count_a, self._stored_count_b = self.counts()
		self.zero()

	def stored_counts(self) -> tuple[int, int]:
		return self._stored_count_a, self._stored_count_b

	def zero(self, side: str | None = None) -> None:
		"""
		Zero counts for 'A', 'B', or both when side is None.
		"""
		if side in (None, 'A', 'a', 'L', 'l'):
			self._sm_a.exec('set(x, 0)')
		if side in (None, 'B', 'b', 'R', 'r'):
			self._sm_b.exec('set(x, 0)')


# Example usage
# if __name__ == '__main__':
# 	import time

# 	enc = DualEdgeCounter(
# 		a1_pin=15, a2_pin=14, b1_pin=13, b2_pin=12, pull=Pin.PULL_UP
# 	)

# 	while True:
# 		count_a, count_b = enc.counts()
# 		diff = count_a - count_b
# 		print(f'A: {count_a} | B: {count_b} | Diff (A-B): {diff}')
# 		time.sleep_ms(200)
