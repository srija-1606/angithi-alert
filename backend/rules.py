"""Safety rules for Angithi Alert.

Fixed rules choose the warning level. AI is never used here.
"""

SOURCES = ("charcoal", "gas", "kerosene", "electric", "none")
FUEL_SOURCES = ("charcoal", "gas", "kerosene")
LANGUAGES = ("en", "te", "hi")
YES_NO_FIELDS = ("opening", "sleeping", "symptoms", "vulnerable", "cord_or_cloth")
ALL_FIELDS = ("source", "language") + YES_NO_FIELDS

DISCLAIMER = (
    "This check cannot measure carbon monoxide and is not a guarantee of safety."
)


def validate(answers):
    """Check the input. Raise ValueError if anything is wrong."""
    if not isinstance(answers, dict):
        raise ValueError("answers must be an object")

    unknown = set(answers) - set(ALL_FIELDS)
    if unknown:
        raise ValueError("unknown fields: " + ", ".join(sorted(unknown)))

    missing = [name for name in ALL_FIELDS if name not in answers]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))

    if answers["source"] not in SOURCES:
        raise ValueError("invalid source")
    if answers["language"] not in LANGUAGES:
        raise ValueError("invalid language")
    for name in YES_NO_FIELDS:
        if type(answers[name]) is not bool:
            raise ValueError(name + " must be true or false")

    return dict(answers)


def assess(answers):
    """Return the warning level and the actions to take."""
    a = validate(answers)
    source = a["source"]
    uses_fuel = source in FUEL_SOURCES
    actions = []

    if uses_fuel and a["symptoms"]:
        level = "emergency"
        actions.append("Get everyone into fresh air now, then call 112.")
        actions.append("Stay in fresh air until help arrives.")
    elif source == "charcoal":
        level = "danger"
        actions.append("Take the burning coal, charcoal or wood out of the room now.")
        actions.append("Do not sleep in a room where it is burning, even with a window open.")
    elif uses_fuel and (a["sleeping"] or not a["opening"]):
        level = "danger"
        actions.append("Turn the heater off.")
        actions.append("Never run a gas or kerosene heater in a closed room or where people sleep.")
    elif uses_fuel:
        level = "caution"
        actions.append("Keep a door or window open for fresh air while it runs.")
        actions.append("Turn it off before anyone goes to sleep.")
    elif source == "electric" and (a["cord_or_cloth"] or a["sleeping"]):
        level = "caution"
        if a["cord_or_cloth"]:
            actions.append("Plug the heater straight into a wall socket, not an extension cord or power strip.")
            actions.append("Keep it at least 3 feet from curtains, bedding and furniture.")
        if a["sleeping"]:
            actions.append("Switch the heater off before going to sleep.")
    else:
        level = "none_found"
        actions.append("Follow the heater maker's instructions.")

    if a["symptoms"] and not uses_fuel:
        actions.append("If anyone feels unwell, get medical help.")

    if a["vulnerable"] and uses_fuel:
        actions.append(
            "Infants, older people and people with heart or breathing illness "
            "are more likely to get sick from carbon monoxide, so take extra care."
        )

    return {"level": level, "actions": actions, "disclaimer": DISCLAIMER}