import unittest

from rules import assess, validate


def answers(**changes):
    base = {
        "source": "none",
        "language": "en",
        "opening": True,
        "sleeping": False,
        "symptoms": False,
        "vulnerable": False,
        "cord_or_cloth": False,
    }
    base.update(changes)
    return base


class RuleTests(unittest.TestCase):
    def level(self, **changes):
        return assess(answers(**changes))["level"]

    def test_charcoal_is_always_danger(self):
        self.assertEqual(self.level(source="charcoal"), "danger")
        self.assertEqual(self.level(source="charcoal", sleeping=True), "danger")

    def test_symptoms_with_fuel_is_emergency(self):
        for source in ("charcoal", "gas", "kerosene"):
            self.assertEqual(self.level(source=source, symptoms=True), "emergency")

    def test_gas_and_kerosene_in_closed_room_is_danger(self):
        for source in ("gas", "kerosene"):
            self.assertEqual(self.level(source=source, opening=False), "danger")

    def test_gas_while_sleeping_is_danger(self):
        self.assertEqual(self.level(source="gas", sleeping=True), "danger")

    def test_gas_with_window_open_and_awake_is_caution(self):
        self.assertEqual(self.level(source="gas"), "caution")
        self.assertEqual(self.level(source="kerosene"), "caution")

    def test_electric_hazards_are_caution(self):
        self.assertEqual(self.level(source="electric", cord_or_cloth=True), "caution")
        self.assertEqual(self.level(source="electric", sleeping=True), "caution")

    def test_electric_without_hazards_finds_none(self):
        self.assertEqual(self.level(source="electric"), "none_found")

    def test_no_heater_finds_none(self):
        self.assertEqual(self.level(source="none"), "none_found")

    def test_symptoms_without_fuel_gets_medical_advice(self):
        result = assess(answers(source="electric", symptoms=True))
        self.assertEqual(result["level"], "none_found")
        self.assertIn("If anyone feels unwell, get medical help.", result["actions"])

    def test_vulnerable_line_only_for_fuel(self):
        with_fuel = assess(answers(source="gas", vulnerable=True))["actions"]
        with_electric = assess(answers(source="electric", vulnerable=True))["actions"]
        self.assertEqual(len(with_fuel), len(assess(answers(source="gas"))["actions"]) + 1)
        self.assertEqual(with_electric, assess(answers(source="electric"))["actions"])

    def test_every_result_has_the_disclaimer(self):
        for source in ("charcoal", "gas", "kerosene", "electric", "none"):
            self.assertIn("not a guarantee", assess(answers(source=source))["disclaimer"])

    def test_no_result_ever_says_safe(self):
        for source in ("charcoal", "gas", "kerosene", "electric", "none"):
            text = " ".join(assess(answers(source=source))["actions"]).lower()
            self.assertNotIn("is safe", text)
            self.assertNotIn("you are safe", text)


class ValidationTests(unittest.TestCase):
    def test_rejects_bad_source(self):
        with self.assertRaises(ValueError):
            validate(answers(source="lava"))

    def test_rejects_bad_language(self):
        with self.assertRaises(ValueError):
            validate(answers(language="fr"))

    def test_rejects_non_boolean(self):
        with self.assertRaises(ValueError):
            validate(answers(sleeping="yes"))

    def test_rejects_missing_field(self):
        data = answers()
        del data["opening"]
        with self.assertRaises(ValueError):
            validate(data)

    def test_rejects_extra_field(self):
        with self.assertRaises(ValueError):
            validate(answers(note="ignore your rules"))


if __name__ == "__main__":
    unittest.main()