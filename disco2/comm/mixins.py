# -*- coding: utf-8 -*-
"""
mixins.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Communication Mixins for Message-Driven Architecture (v2).

Provides standardized interfaces for components that participate in the
queue-based communication architecture:

- MessageProducerMixin: For components that send messages to Dispatcher
  (e.g. load.py, GUI widgets). Provides dispatcher_queue property and
  send_to_dispatcher() method.
- MessageConsumerMixin: For components that receive messages from a queue
  (e.g. DbProcessor, ScreenshotProcessor). Provides input_queue property
  and receive_message() method.
- QueryableMixin: For components that perform synchronous queries to the
  database via DbQueryMessage/DbResponseMessage round-trip with timeout.
"""

from inspect import currentframe
from typing import Optional, Any
from queue import Queue

import queue

from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.comm.messages import DiscoMessage, DbQueryMessage, DbResponseMessage


class MessageProducerMixin(BData):
    """Mixin for components that produce messages (send to Dispatcher).

    Examples: GUI Widgets, Load.py (Client).
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in mixins."""

        # MessageProducerMixin
        DISPATCHER_QUEUE: str = "__dispatcher_queue__"

    # #[PUBLIC PROPERTIES]#################################################################

    @property
    def dispatcher_queue(self) -> Queue | MessageQueue:
        """Get dispatcher queue."""
        queue_var = self._get_data(key=self.__Keys.DISPATCHER_QUEUE)
        if queue_var is None:
            raise Raise.error(
                "Dispatcher queue not initialized in Producer",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_var

    # #[PUBLIC METHODS]####################################################################

    def send_to_dispatcher(self, msg: DiscoMessage) -> None:
        """Send message to the central Dispatcher.

        ### Arguments:
        * msg: DiscoMessage - The message object to send.
        """
        if not isinstance(msg, DiscoMessage):
            raise Raise.error(
                f"Expected DiscoMessage, got {type(msg)}",
                TypeError,
                self._c_name,
                currentframe(),
            )

        self.dispatcher_queue.put(msg)

    # #[PRIVATE METHODS]###################################################################

    def _init_producer(self, dispatcher_queue: Queue | MessageQueue) -> None:
        """Initialize producer with dispatcher's input queue.

        ### Arguments:
        * dispatcher_queue: Queue - The main input queue of the Dispatcher.
        """
        self._set_data(
            key=self.__Keys.DISPATCHER_QUEUE,
            value=dispatcher_queue,
            set_default_type=Queue,
        )


class MessageConsumerMixin(BData):
    """Mixin for components that consume messages (Workers/Processors).

    Examples: DbProcessor, ScreenshotProcessor.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in mixins."""

        # MessageConsumerMixin
        INPUT_QUEUE: str = "__input_queue__"

    # #[PUBLIC PROPERTIES]#################################################################

    @property
    def input_queue(self) -> Queue | MessageQueue:
        """Get consumer's input queue."""
        queue_var = self._get_data(key=self.__Keys.INPUT_QUEUE)
        if queue_var is None:
            # Auto-initialize if accessed before init (fail-safe or raise error?)
            # Better to raise error to enforce proper initialization lifecycle
            raise Raise.error(
                "Input queue not initialized in Consumer",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_var

    # #[PUBLIC METHODS]####################################################################

    def process_message(self, msg: DiscoMessage) -> None:
        """Process incoming message.

        Abstract method - must be implemented by the consumer class.
        """
        raise NotImplementedError(f"{self._c_name} must implement process_message()")

    # #[PRIVATE METHODS]###################################################################

    def _init_consumer(
        self, input_queue: Optional[Queue | MessageQueue] = None
    ) -> None:
        """Initialize consumer with an input queue.

        If no queue is provided, a new one is created.
        """
        queue_type = Queue
        if input_queue is None:
            input_queue = DiscoMessageQueue()
            queue_type = DiscoMessageQueue
        elif isinstance(input_queue, MessageQueue):
            queue_type = MessageQueue

        self._set_data(
            key=self.__Keys.INPUT_QUEUE,
            value=input_queue,
            set_default_type=queue_type,
        )


class QueryableMixin(MessageProducerMixin):
    """Mixin for GUI components that need to query the database via Dispatcher.

    Implements the Request-Reply pattern.
    """

    # #[PUBLIC METHODS]####################################################################

    def query_database(
        self, query_object: Any, timeout: float = 5.0
    ) -> Optional[DbResponseMessage]:
        """Send a synchronous query to the database and wait for response.

        WARNING: This is a blocking call! Use with caution in GUI thread.
        For non-blocking UI, prefer using 'after' callbacks with a polling mechanism,
        but this method provides a simple interface for linear logic.

        ### Arguments:
        * query_object: Any - The DTO describing the query (e.g. QStarSystem).
        * timeout: float - Max wait time in seconds.

        ### Returns:
        * DbResponseMessage - The response with data.
        * None - If timeout occurred.
        """
        # Create a temporary private queue for the reply
        reply_queue = MessageQueue()

        # Wrap query in DbQueryMessage
        msg = DbQueryMessage(query_object=query_object, reply_queue=reply_queue)

        # Send to Dispatcher (inherited from Producer)
        self.send_to_dispatcher(msg)

        # Wait for response
        try:
            response = reply_queue.get(timeout=timeout)
            if isinstance(response, DbResponseMessage):
                return response
            else:
                # Should not happen if protocol is followed
                return None
        except queue.Empty:
            return None


# #[EOF]#############################################################################
