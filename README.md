akai-midi-mix remote script v 1

In file change max value from 1 to 8 slider wothout master slider.
You can change it in file ControlElementUtils.py
Tested with Ableton Live 12.2.5 and AKAI MidiMix controller.

Upper CC limit for channel faders. This value maps to Ableton's volume range.
The conversion is linear in CC space (0..127) and applied to the dB volume as:
volume_dB = 20 * log10(normalized_value) where normalized_value = MAX_VOLUME_CC / 127
 Reference values (approximate):
100  ->  -1.1 dB
95   ->  -1.7 dB
90   ->  -2.4 dB
83   ->  -3.0 dB  (default)
75   ->  -4.4 dB
64   ->  -6.0 dB

MAX_VOLUME_CC = 83
