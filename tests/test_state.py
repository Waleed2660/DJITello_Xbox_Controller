import threading

from input.button_map import Action
from input.state import FlightIntent


def test_default_velocity_is_zero():
    intent = FlightIntent()
    assert intent.get_velocity() == (0, 0, 0, 0)


def test_set_velocity_updates_only_given_fields():
    intent = FlightIntent()
    intent.set_velocity(left_right=10, yaw=5)
    assert intent.get_velocity() == (10, 0, 0, 5)

    intent.set_velocity(forward_back=-20)
    assert intent.get_velocity() == (10, -20, 0, 5)


def test_reset_velocity_zeroes_everything():
    intent = FlightIntent()
    intent.set_velocity(left_right=10, forward_back=20, up_down=30, yaw=40)
    intent.reset_velocity()
    assert intent.get_velocity() == (0, 0, 0, 0)


def test_actions_are_queued_and_drained_in_order():
    intent = FlightIntent()
    intent.push_action(Action.TAKEOFF)
    intent.push_action(Action.LAND)

    drained = intent.drain_actions()
    assert drained == [Action.TAKEOFF, Action.LAND]
    # Draining clears the queue.
    assert intent.drain_actions() == []


def test_concurrent_writes_do_not_corrupt_state():
    intent = FlightIntent()

    def push_many():
        for _ in range(1000):
            intent.push_action(Action.RESET_MOTION)

    threads = [threading.Thread(target=push_many) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(intent.drain_actions()) == 4000
