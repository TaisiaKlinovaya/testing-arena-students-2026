"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""

import pytest

from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


def test_parse_time_regular_time():
    assert parse_time("14:21") == 861
    assert parse_time("00:00") == 0
    assert parse_time("23:59") == 1439
    assert parse_time("9:05") == 545
    assert parse_time("09:05") == 545
    assert parse_time("9:5") == 545
    assert parse_time("0:59") == 59

#wenn mehr als ein coln vorkommt, wird ein Fehler gemeldet. Uhrzeit ist in dem Falle nicht wichtig, kann beliebig gewählt werden
def test_parse_time_requires_exactly_one_colon():
    assert parse_time("12:30") == 750

    for invalid_time in ("12:30:00", "1230"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


def test_parse_time_requires_two_numeric_parts():
    assert parse_time("12:30") == 750

    for invalid_time in (":30", "12:", "ab:30", "12:xx"):
        with pytest.raises(ValueError):
            parse_time(invalid_time)


def test_parse_time_allows_optionalist_zeros():
    assert parse_time("09:05") == 545
    assert parse_time("9:05") == 545
    assert parse_time("9:5") == 545



def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)
    


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)
