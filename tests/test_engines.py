# -*- coding: utf-8 -*-
"""
test_engines.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 15.10.2025, 19:30:06

Purpose: tests for engines module.
"""
import unittest
from typing import Dict, Any
from disco2.engines import Disco2, _Keys, EdJournalDispatcher


class TestEngines(unittest.TestCase):
    """Tests for Disco2 class."""

    def test_journal_dispatcher_puts_item_on_queue(self) -> None:
        """Test if journal_dispatcher correctly adds an item to the queue."""
        # setup
        disco = Disco2()
        dispatcher: EdJournalDispatcher = disco._get_data(_Keys.EJD)
        self.assertEqual(dispatcher.queue.qsize(), 0)
        cmdr: str = "TestCmdr"
        journal: Dict[str, Any] = {"event": "FSDJump", "StarSystem": "Sol"}

        # call
        disco.journal_dispatcher(cmdr, journal)

        # assert
        self.assertEqual(dispatcher.queue.qsize(), 1)
        item = dispatcher.queue.get()
        self.assertEqual(item, (cmdr, journal))


class TestEdJournalDispatcher(unittest.TestCase):
    """Tests for EdJournalDispatcher class."""

    def test_run_method_processes_queue_item(self) -> None:
        """Test if the run method correctly processes an item from the queue."""
        from unittest.mock import patch, MagicMock, PropertyMock

        dispatcher = EdJournalDispatcher()

        # Add a fake entry to the queue
        fake_cmdr = "TestCmdr"
        fake_journal = {"event": "TestEvent"}
        dispatcher.queue.put((fake_cmdr, fake_journal))

        # Mock the processing method that we will create later
        with patch.object(dispatcher, '_process_entry', MagicMock()) as mock_process_entry:
            # Mock the 'stopped' property to control the run loop
            with patch.object(
                type(dispatcher), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                # First call returns False (don't stop), subsequent calls return True (stop)
                mock_stopped.side_effect = [False, True]

                # Call the run method (which we will create)
                dispatcher.run()  # type: ignore

            # Assert that our processing method was called once with the correct arguments
            mock_process_entry.assert_called_once_with(fake_cmdr, fake_journal)


# #[EOF]#######################################################################
