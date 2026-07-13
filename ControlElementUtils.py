# Decompiled with PyLingual (https://pylingual.io)
# Internal filename: '..\\..\\..\\output\\Live\\win_64_static\\Release\\python-bundle\\MIDI Remote Scripts\\MIDI_Mix\\ControlElementUtils.py'
# Bytecode version: 3.11a7e (3495)
# Source timestamp: 2025-06-13 11:26:15 UTC (1749813975)

import Live
from _Framework.ButtonElement import ButtonElement
from _Framework.ButtonMatrixElement import ButtonMatrixElement
from _Framework.Dependency import depends
from _Framework.EncoderElement import EncoderElement
from _Framework.InputControlElement import MIDI_CC_TYPE, MIDI_NOTE_TYPE
from _Framework.SliderElement import SliderElement


# Upper CC limit for the 8 channel faders. This value maps to Ableton's volume range.
# The conversion is linear in CC space (0..127) and applied to the dB volume as:
#   volume_dB = 20 * log10(normalized_value) where normalized_value = MAX_CHANNEL_VOLUME_CC / 127
#
# Reference values (approximate):
#   100  ->  -1.1 dB
#   95   ->  -1.7 dB
#   90   ->  -2.4 dB
#   83   ->  -3.0 dB  (default)
#   75   ->  -4.4 dB
#   64   ->  -6.0 dB
MAX_CHANNEL_VOLUME_CC = 83

# Upper CC limit for the master fader. The same logarithmic mapping applies as above.
# With a standard Ableton master fader range of -inf to +6 dB, this controls the ceiling.
# Reference values (assuming +6 dB = CC 127):
#   127 ->  +6.0 dB  (no limit)
#   100 ->  +0.1 dB
#   95  ->  -0.7 dB
#   90  ->  -1.6 dB
#   83  ->  -3.0 dB
#   75  ->  -4.7 dB
#   64  ->  -6.7 dB (roughly 0 dB in track-volume terms)
# Set to a value such that the master fader reaches 0 dB at the top:
#   normalized = 1.0 / 10^(6/20) ~= 0.501, times 127 ~= 64
MAX_MASTER_VOLUME_CC = 64


class LimitedSliderElement(SliderElement):
    def __init__(self, *args, max_volume_cc=MAX_CHANNEL_VOLUME_CC, **kwargs):
        super(LimitedSliderElement, self).__init__(*args, **kwargs)
        self._max_volume_cc = max_volume_cc
        self._target_parameter = None
        self._parameter_listener = None
        self._value_listener_installed = False
        self._in_feedback = False

    def connect_to(self, parameter):
        self.release_parameter()
        self._target_parameter = parameter
        if not self._value_listener_installed:
            self.add_value_listener(self._on_value)
            self._value_listener_installed = True
        if parameter is not None:
            self._parameter_listener = lambda: self._on_parameter_value()
            parameter.add_value_listener(self._parameter_listener)

    def release_parameter(self):
        if self._target_parameter is not None and self._parameter_listener is not None:
            try:
                self._target_parameter.remove_value_listener(self._parameter_listener)
            except RuntimeError:
                pass
        self._target_parameter = None
        self._parameter_listener = None

    def _on_value(self, value):
        if self._target_parameter is not None and not self._in_feedback:
            limited = min(int(value), self._max_volume_cc)
            normalized = limited / 127.0
            param = self._target_parameter
            new_value = param.min + normalized * (param.max - param.min)
            try:
                param.begin_gesture()
                param.value = new_value
                param.end_gesture()
            except AttributeError:
                param.value = new_value

    def _on_parameter_value(self):
        if self._target_parameter is not None:
            param = self._target_parameter
            normalized = (param.value - param.min) / (param.max - param.min)
            midi_value = int(round(normalized * 127.0))
            self._in_feedback = True
            try:
                self.send_value(midi_value)
            finally:
                self._in_feedback = False


@depends(skin=None)
def make_button(identifier, name, skin=None):
    return ButtonElement(True, MIDI_NOTE_TYPE, 0, identifier, name=name, skin=skin)


def make_slider(identifier, name, limited=True, max_volume_cc=MAX_CHANNEL_VOLUME_CC):
    if limited:
        return LimitedSliderElement(MIDI_CC_TYPE, 0, identifier, name=name, max_volume_cc=max_volume_cc)
    return SliderElement(MIDI_CC_TYPE, 0, identifier, name=name)


def make_encoder(identifier, name):
    return EncoderElement(MIDI_CC_TYPE, 0, identifier, map_mode=Live.MidiMap.MapMode.absolute, name=name)


def make_button_row(identifier_sequence, element_factory, name):
    return ButtonMatrixElement(rows=[[element_factory(identifier, name + '_%d' % index)] for index, identifier in enumerate(identifier_sequence)])
