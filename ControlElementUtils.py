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


MAX_VOLUME_CC = 83


class ScaledSliderElement(SliderElement):
    def _do_receive_value(self, value):
        scaled = int(round(value * MAX_VOLUME_CC / 127.0))
        super()._do_receive_value(scaled)


class HardCappedSliderElement(SliderElement):
    def _do_receive_value(self, value):
        super()._do_receive_value(min(value, MAX_VOLUME_CC))


@depends(skin=None)
def make_button(identifier, name, skin=None):
    return ButtonElement(True, MIDI_NOTE_TYPE, 0, identifier, name=name, skin=skin)


def make_slider(identifier, name):
    return ScaledSliderElement(MIDI_CC_TYPE, 0, identifier, name=name)


def make_hard_capped_slider(identifier, name):
    return HardCappedSliderElement(MIDI_CC_TYPE, 0, identifier, name=name)


def make_encoder(identifier, name):
    return EncoderElement(MIDI_CC_TYPE, 0, identifier, map_mode=Live.MidiMap.MapMode.absolute, name=name)


def make_button_row(identifier_sequence, element_factory, name):
    return ButtonMatrixElement(rows=[[element_factory(identifier, name + '_%d' % index)] for index, identifier in enumerate(identifier_sequence)])
