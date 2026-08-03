from input.button_map import Action, Button, BUTTON_ACTIONS, HAT_ACTIONS


def test_all_button_actions_map_to_valid_buttons():
    for button in BUTTON_ACTIONS:
        assert isinstance(button, Button)


def test_button_actions_are_unique_per_button():
    buttons = list(BUTTON_ACTIONS.keys())
    assert len(buttons) == len(set(buttons))


def test_hat_directions_map_to_flip_actions():
    expected = {
        (1, 0): Action.FLIP_RIGHT,
        (-1, 0): Action.FLIP_LEFT,
        (0, 1): Action.FLIP_FORWARD,
        (0, -1): Action.FLIP_BACK,
    }
    assert HAT_ACTIONS == expected


def test_takeoff_and_land_are_mapped():
    assert BUTTON_ACTIONS[Button.Y] is Action.TAKEOFF
    assert BUTTON_ACTIONS[Button.A] is Action.LAND
