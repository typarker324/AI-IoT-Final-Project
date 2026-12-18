from gpiozero import OutputDevice
from time import sleep

RELAY_PIN = 17
relay = OutputDevice(RELAY_PIN, active_high=False)

def water_pump(seconds: float):
    """Run the pump for the given number of seconds, then shut it off."""
    relay.on()
    try:
        sleep(seconds)
    finally:
        relay.off()

def deficit_to_seconds(deficit_ml: float) -> float:
    """Convert predicted water deficit (mL) to pump seconds, with a safety cap."""
    ml_per_second = 2.5  # measure this yourself: run pump 5s into a cup, divide mL by 5
    seconds = deficit_ml / ml_per_second
    return max(0.0, min(seconds, 30.0))  # never run more than 30s in one go