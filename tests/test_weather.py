"""Tests für das weather-Modul (siehe SPECIFICATION.md).

Aufgeteilt nach Funktion und jeweils nach: gewöhnliche Beispiele, Grenzwerte,
Spezialfälle, ungültige Eingaben und Seiteneffekte.
"""

import copy
import math

import pytest

from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


# parse_time
# ---------------------------------------------------------------------------

# gewöhnliche Beispiele

def test_parse_time_regular_time():
    assert parse_time("14:21") == 861
    assert parse_time("00:00") == 0
    assert parse_time("23:59") == 1439


def test_parse_time_leading_zeros_are_optional():
    assert parse_time("9:05") == 545
    assert parse_time("09:05") == 545
    assert parse_time("9:5") == 545


# Grenzwerte

def test_parse_time_smallest_valid_value():
    assert parse_time("0:0") == 0


def test_parse_time_largest_valid_value():
    assert parse_time("23:59") == 1439


def test_parse_time_hours_and_minutes_at_their_limits():
    assert parse_time("0:59") == 59
    assert parse_time("23:0") == 1380


# Spezialfälle / ungültige Eingaben

# genau ein Doppelpunkt, sonst Fehler
def test_parse_time_exactly_one_colon():
    for invalid_time in ("1430", "12:30:00"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


# Stunde und Minute dürfen nicht leer sein
def test_parse_time_empty_parts():
    for invalid_time in (":30", "12:", ":"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


def test_parse_time_non_numeric_parts():
    for invalid_time in ("ab:30", "12:xx"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


def test_parse_time_hours_out_of_range():
    for invalid_time in ("24:00", "-1:00"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


def test_parse_time_minutes_out_of_range():
    for invalid_time in ("12:60", "12:-1"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


# int(" 12") würde in Python funktionieren, die Spezifikation sagt aber: Fehler
def test_parse_time_rejects_whitespace():
    for invalid_time in (" 12:30", "12:30 ", "12 :30"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


# parse_measurement
# ---------------------------------------------------------------------------

# gewöhnliche Beispiele

def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)


def test_parse_measurement_strips_whitespace_around_all_fields():
    assert parse_measurement(" Köln ; 14:21 ; 21.7 ") == ("Köln", 861, 21.7)


def test_parse_measurement_keeps_spaces_inside_city_name():
    assert parse_measurement("Bad Homburg;09:05;10.0") == ("Bad Homburg", 545, 10.0)


#Grenzwerte und Spezialfälle

def test_parse_measurement_accepts_scientific_notation():
    assert parse_measurement("Köln;14:21;1e2") == ("Köln", 861, 100.0)


def test_parse_measurement_accepts_negative_and_huge_temperatures():
    assert parse_measurement("Köln;14:21;-273.15")[2] == -273.15
    assert parse_measurement("Köln;14:21;99999.9")[2] == 99999.9


def test_parse_measurement_accepts_nan_and_inf():
    assert math.isnan(parse_measurement("Köln;14:21;nan")[2])
    assert parse_measurement("Köln;14:21;inf")[2] == math.inf
    assert parse_measurement("Köln;14:21;-inf")[2] == -math.inf


def test_parse_measurement_keeps_unicode_city_name():
    assert parse_measurement("Düsseldorf;08:30;12.5")[0] == "Düsseldorf"
    assert parse_measurement("Malmö;08:30;12.5")[0] == "Malmö"


# ungültige Eingaben

def test_parse_measurement_rejects_non_string_input():
    for invalid_line in (None, 42, 21.7, ["Köln", "14:21", "21.7"]):
        with pytest.raises(ValueError):
            parse_measurement(invalid_line)


def test_parse_measurement_requires_exactly_three_fields():
    for invalid_line in ("Köln;14:21", "Köln;14:21;21.7;extra"):
        with pytest.raises(ValueError):
            parse_measurement(invalid_line)


def test_parse_measurement_rejects_empty_city():
    with pytest.raises(ValueError):
        parse_measurement(";14:21;21.7")


def test_parse_measurement_rejects_city_with_only_whitespace():
    with pytest.raises(ValueError):
        parse_measurement("   ;14:21;21.7")


def test_parse_measurement_rejects_invalid_time():
    with pytest.raises(ValueError):
        parse_measurement("Köln;24:00;21.7")


def test_parse_measurement_rejects_invalid_temperature():
    for invalid_line in ("Köln;14:21;warm", "Köln;14:21;"):
        with pytest.raises(ValueError):
            parse_measurement(invalid_line)


def test_parse_measurement_rejects_empty_line():
    with pytest.raises(ValueError):
        parse_measurement("")


# filter_by_temperature
# ---------------------------------------------------------------------------

# gewöhnliche Beispiele

def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_filter_by_temperature_returns_several_matches():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
        ("Essen", 930, 16.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5),
        ("Essen", 930, 16.0),
    ]


def test_filter_by_temperature_keeps_order_of_matches():
    measurements = [
        ("Bonn", 900, 19.0),
        ("Köln", 600, 16.0),
        ("Essen", 700, 18.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == measurements


#Grenzwerte

def test_filter_by_temperature_lower_bound_is_inclusive():
    measurements = [("Köln", 600, 15.0), ("Bonn", 700, 14.9)]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [("Köln", 600, 15.0)]


def test_filter_by_temperature_upper_bound_is_inclusive():
    measurements = [("Köln", 600, 20.0), ("Bonn", 700, 20.1)]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [("Köln", 600, 20.0)]


def test_filter_by_temperature_lower_equals_upper():
    measurements = [
        ("Köln", 600, 18.0),
        ("Bonn", 700, 18.5),
        ("Essen", 800, 18.0),
    ]

    assert filter_by_temperature(measurements, 18.0, 18.0) == [
        ("Köln", 600, 18.0),
        ("Essen", 800, 18.0),
    ]


def test_filter_by_temperature_empty_list():
    assert filter_by_temperature([], 0.0, 30.0) == []


def test_filter_by_temperature_no_matches():
    measurements = [("Köln", 600, 5.0), ("Bonn", 700, 35.0)]

    assert filter_by_temperature(measurements, 15.0, 20.0) == []


# Spezialfälle

def test_filter_by_temperature_keeps_duplicates():
    measurements = [
        ("Köln", 600, 18.0),
        ("Köln", 600, 18.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Köln", 600, 18.0),
        ("Köln", 600, 18.0),
    ]


def test_filter_by_temperature_returns_new_list_even_if_everything_matches():
    measurements = [("Köln", 600, 18.0), ("Bonn", 700, 19.0)]

    result = filter_by_temperature(measurements, 0.0, 30.0)

    assert result == measurements
    assert result is not measurements


# ungültige Eingaben

def test_filter_by_temperature_rejects_lower_greater_than_upper():
    with pytest.raises(ValueError):
        filter_by_temperature([("Köln", 600, 18.0)], 20.0, 15.0)


# Seiteneffekte

def test_filter_by_temperature_does_not_change_input():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]
    original = copy.deepcopy(measurements)

    filter_by_temperature(measurements, 15.0, 20.0)

    assert measurements == original


def test_filter_by_temperature_result_can_be_changed_independently():
    measurements = [("Köln", 600, 18.0), ("Bonn", 700, 19.0)]
    original = copy.deepcopy(measurements)

    result = filter_by_temperature(measurements, 0.0, 30.0)
    result.append(("Essen", 800, 20.0))
    result.clear()

    assert measurements == original


# average_temperature
# ---------------------------------------------------------------------------

# gewöhnliche Beispiele

def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_average_temperature_ignores_other_cities():
    measurements = [
        ("Köln", 600, 10.0),
        ("Bonn", 650, 30.0),
        ("Köln", 720, 20.0),
        ("Essen", 800, -5.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_average_temperature_single_measurement():
    measurements = [("Köln", 600, 12.3), ("Bonn", 700, 30.0)]

    assert average_temperature(measurements, "Köln") == 12.3


#Grenzwerte und Spezialfälle

def test_average_temperature_uses_all_matching_measurements():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 700, 20.0),
        ("Köln", 800, 30.0),
        ("Köln", 900, 40.0),
    ]

    assert average_temperature(measurements, "Köln") == 25.0


def test_average_temperature_counts_identical_measurements_twice():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 600, 10.0),
        ("Köln", 700, 40.0),
    ]

    assert average_temperature(measurements, "Köln") == pytest.approx(20.0)


def test_average_temperature_is_case_sensitive():
    measurements = [
        ("Köln", 600, 10.0),
        ("köln", 700, 30.0),
    ]

    assert average_temperature(measurements, "Köln") == 10.0
    assert average_temperature(measurements, "köln") == 30.0


def test_average_temperature_different_case_is_no_match():
    measurements = [("Köln", 600, 10.0)]

    with pytest.raises(ValueError):
        average_temperature(measurements, "KÖLN")


#ungültige Eingaben

def test_average_temperature_city_without_measurements():
    measurements = [("Köln", 600, 10.0), ("Bonn", 700, 20.0)]

    with pytest.raises(ValueError):
        average_temperature(measurements, "Essen")


def test_average_temperature_empty_list():
    with pytest.raises(ValueError):
        average_temperature([], "Köln")


def test_average_temperature_does_not_change_input():
    measurements = [
        ("Köln", 600, 10.0),
        ("Bonn", 650, 30.0),
        ("Köln", 720, 20.0),
    ]
    original = copy.deepcopy(measurements)

    average_temperature(measurements, "Köln")

    assert measurements == original


# hottest_measurement
# ---------------------------------------------------------------------------


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)


def test_hottest_measurement_single_element():
    assert hottest_measurement([("Köln", 600, 10.0)]) == ("Köln", 600, 10.0)


def test_hottest_measurement_tie_takes_earliest_time():
    measurements = [
        ("Köln", 600, 25.0),
        ("Bonn", 900, 25.0),
        ("Essen", 700, 25.0),
    ]

    assert hottest_measurement(measurements) == ("Köln", 600, 25.0)

def test_hottest_measurement_tie_does_not_depend_on_input_order():
    measurements = [
        ("Bonn", 900, 25.0),
        ("Essen", 700, 25.0),
        ("Köln", 600, 25.0),
    ]

    assert hottest_measurement(measurements) == ("Köln", 600, 25.0)


def test_hottest_measurement_tie_in_temperature_and_time_takes_first():
    measurements = [
        ("Bonn", 600, 25.0),
        ("Köln", 600, 25.0),
        ("Essen", 600, 25.0),
    ]

    assert hottest_measurement(measurements) == ("Bonn", 600, 25.0)


def test_hottest_measurement_works_with_tuple_as_input():
    measurements = (
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
    )

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)


def test_hottest_measurement_with_only_negative_temperatures():
    measurements = [
        ("Köln", 600, -10.0),
        ("Bonn", 700, -2.0),
        ("Essen", 800, -5.0),
    ]

    assert hottest_measurement(measurements) == ("Bonn", 700, -2.0)


def test_hottest_measurement_empty_list():
    with pytest.raises(ValueError):
        hottest_measurement([])


def test_hottest_measurement_empty_tuple():
    with pytest.raises(ValueError):
        hottest_measurement(())


def test_hottest_measurement_does_not_change_input():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]
    original = copy.deepcopy(measurements)

    hottest_measurement(measurements)

    assert measurements == original
