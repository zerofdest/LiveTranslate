"""Fixed source and request-local context for startup timing."""

CONTEXT = (
    "We lost the eastern bridge, so everyone needs to regroup at the abandoned warehouse near the river.\n"
    "Sarah is still outside the building. She took the only working truck to pick up the others.\n"
    "I can't see her marker on the map anymore. Does anyone know whether she made it back?"
)
SOURCE = (
    "Okay, wait, wait, I think I see her now. She's coming down the road from the north, "
    "but there's another vehicle right behind her, and I'm pretty sure those are the same guys "
    "who attacked us at the bridge earlier. Don't shoot yet, because if you miss and hit her truck, "
    "we're going to lose pretty much everything we spent the last two hours collecting.\x20\x20"
)


class _SampleGlossary:
    """The supplied example includes a preselected term from the context."""

    def match(self, text):
        return [{"source": "ca", "target": "ca"}]


GLOSSARY = _SampleGlossary()
