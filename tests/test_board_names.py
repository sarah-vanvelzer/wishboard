from app.pinterest import fill_board_names
from app.schemas import Pin


# Makes a fake pin so each test stays short
def make_pin(source_id, board="", board_id=""):
    return Pin(source="pinterest", source_id=source_id, board=board, board_id=board_id)


def test_fills_missing_name_from_matching_board_id():
    # Set up: same board ID, but only the first pin has a name
    pins = [
        make_pin("1", board="health", board_id="100"),
        make_pin("2", board_id="100"),
    ]

    # Run
    fill_board_names(pins)

    # Check: pins[1] is the second pin
    assert pins[1].board == "health"

def test_unknown_board_id_stays_blank():
    # Set up: a pin with board ID that doesn't match any other pin
    pins = [
        make_pin("1", board="health", board_id="100"),
        make_pin("2", board_id="200"),
    ]

    # Run
    fill_board_names(pins)

    # Check: pins[1] is the second pin
    assert pins[1].board == ""

def test_does_not_overwrite_existing_name():
    # Set up: two pins with same board IDs but different names
    pins = [
        make_pin("1", board="health", board_id="100"),
        make_pin("2", board="fitness", board_id="100"),
    ]

    # Run
    fill_board_names(pins)

    # Check: pins[1] is the second pin
    assert pins[0].board == "health"
    assert pins[1].board == "fitness"
