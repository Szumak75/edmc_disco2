"""Tests for the Disco2-to-QueueTool compatibility adapter.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Verify legacy message forwarding and QueueTool worker handling.
"""

from threading import Event
from unittest import TestCase

from disco2.comm.messages import (
    CapiDataMessage,
    RawJournalMessage,
    ScreenshotProcessingMessage,
    StatusMessage,
)
from disco2.comm.queuetool_adapter import (
    CapiDataMessageWorker,
    DiscoMessageQueue,
    DiscoMessageQueueBridge,
    DiscoMessageWorker,
    StatusMessageWorker,
)
from disco2.jsktoolbox.queuetool import Envelope, MessageQueue


class _StatusOwner:
    """Capture status messages handled by the migrated worker."""

    def __init__(self) -> None:
        self.received: list[StatusMessage] = []
        self.completed = Event()

    def _process_entry(self, message: StatusMessage) -> None:
        self.received.append(message)
        self.completed.set()


class _CapiOwner:
    """Capture CAPI messages handled by the migrated worker."""

    def __init__(self) -> None:
        self.received: list[CapiDataMessage] = []
        self.completed = Event()

    def _process_entry(self, message: CapiDataMessage) -> None:
        self.received.append(message)
        self.completed.set()


class _GenericOwner:
    """Capture messages handled by the generic legacy worker."""

    def __init__(self) -> None:
        self.received: list[RawJournalMessage] = []
        self.completed = Event()

    def process_message(self, message: RawJournalMessage) -> None:
        self.received.append(message)
        self.completed.set()


class TestQueueToolAdapter(TestCase):
    """Verify the first Disco2 QueueTool migration boundary."""

    def test_status_worker_handles_message(self) -> None:
        """Process one status message through MessageWorker."""
        target: MessageQueue = MessageQueue()
        owner = _StatusOwner()
        worker = StatusMessageWorker(target, owner)
        message = StatusMessage("worker")

        worker.start()
        target.put(Envelope(message))
        self.assertTrue(owner.completed.wait(timeout=1.0))
        worker.request_stop()
        worker.join(timeout=1.0)

        self.assertEqual(owner.received, [message])
        self.assertFalse(worker.is_alive())

    def test_capi_worker_handles_capi_message(self) -> None:
        """Process one CAPI message through MessageWorker."""
        target: MessageQueue = MessageQueue()
        owner = _CapiOwner()
        worker = CapiDataMessageWorker(target, owner)
        message = CapiDataMessage("cmdr_data", {"commander": "test"}, False)

        worker.start()
        target.put(Envelope(message))
        self.assertTrue(owner.completed.wait(timeout=1.0))
        worker.request_stop()
        worker.join(timeout=1.0)

        self.assertEqual(owner.received, [message])
        self.assertFalse(worker.is_alive())

    def test_generic_worker_dispatches_expected_legacy_type(self) -> None:
        """Dispatch one typed legacy message to a processor."""
        target: MessageQueue = MessageQueue()
        owner = _GenericOwner()
        worker = DiscoMessageWorker(target, owner, RawJournalMessage)
        message = RawJournalMessage("cmdr", False, {"event": "Test"})

        worker.start()
        target.put(Envelope(message))
        self.assertTrue(owner.completed.wait(timeout=1.0))
        worker.request_stop()
        worker.join(timeout=1.0)

        self.assertEqual(owner.received, [message])
        self.assertFalse(worker.is_alive())

    def test_generic_worker_dispatches_screenshot_messages(self) -> None:
        """Dispatch one screenshot message through the generic adapter."""
        target: MessageQueue = MessageQueue()
        owner = _GenericOwner()
        worker = DiscoMessageWorker(target, owner, ScreenshotProcessingMessage)
        message = ScreenshotProcessingMessage(
            filename="test.bmp",
            width=1,
            height=1,
            system="Sol",
            body="Earth",
            cmdr="cmdr",
            timestamp="2026-12-19T22:00:00Z",
        )

        worker.start()
        target.put(Envelope(message))
        self.assertTrue(owner.completed.wait(timeout=1.0))
        worker.request_stop()
        worker.join(timeout=1.0)

        self.assertEqual(owner.received, [message])
        self.assertFalse(worker.is_alive())

    def test_generic_worker_dispatches_domain_message_directly(self) -> None:
        """Dispatch a QueueTool-compatible domain message without wrapping."""
        source: DiscoMessageQueue[RawJournalMessage] = DiscoMessageQueue()
        target: MessageQueue = MessageQueue()
        owner = _GenericOwner()
        worker = DiscoMessageWorker(
            target,
            owner,
            RawJournalMessage,
        )
        bridge = DiscoMessageQueueBridge(
            source,
            target,
        )
        message = RawJournalMessage("cmdr", False, {"event": "Direct"})

        worker.start()
        bridge.start()
        source.put(message)
        self.assertTrue(owner.completed.wait(timeout=1.0))
        bridge.request_stop()
        bridge.join(timeout=1.0)
        worker.request_stop()
        worker.join(timeout=1.0)

        self.assertEqual(owner.received, [message])
        self.assertFalse(worker.is_alive())


# #[EOF]########################################################################
