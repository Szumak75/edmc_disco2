# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Main plugin controller for Disco2 EDMC plugin.

Provides the Disco2 class which coordinates journal event processing,
background workers, and GUI components. Implements the controller tier
of the application architecture: App (lifecycle) → Disco2 (controller)
→ EdJournalDispatcher (worker).
"""

import copy
import os
from queue import Empty
import threading
import time
from disco2.comm.messages import CapiDataMessage, LocationMessage
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.core.app import App
from disco2.data import Configuration, StarSystemData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.queuetool import MessageQueue

from inspect import currentframe
from typing import Any, Dict, List, Optional, Union, TYPE_CHECKING
import tkinter as tk
from disco2.jsktoolbox.tktool import CreateToolTip
from disco2.keys import EDCapiEventNames, ResponseDbQueryStatusKeys
from disco2.modules import (
    CapiDiagnosticProcessor,
    PicConverter,
    StatusProcessor,
)
from disco2.data import CurrentStarSystemMixin, JumpToStarSystemMixin

if TYPE_CHECKING:
    from disco2.comm.dispatcher import Dispatcher
    from disco2.comm.db_processor import DbProcessor
    from disco2.modules import ScreenshotProcessor, VesselProcessor

# Optional EDMC imports (not available during testing)
try:
    from theme import theme
    import myNotebook as nb
except ImportError:
    # Mock for testing environment
    theme = None  # type: ignore
    nb = None  # type: ignore

from disco2.dialogs import Disco2MainDialog
from disco2.data import CurrentStarSystem, JumpToStarSystem


class Disco2(LoggingComponentMixin, CurrentStarSystemMixin, JumpToStarSystemMixin):
    """Main controller for Disco2 plugin journal event coordination.

    Coordinates journal event processing by dispatching events to the
    background Dispatcher worker. Implements the controller tier
    of the application architecture.

    Inherits LoggingComponentMixin for automatic logger attachment,
    providing access to logging methods via self.logger.

    Typical usage:
        disco = Disco2(server=app.logging_server)
        disco.logger.message_info = "Plugin initialized"
        disco.journal_dispatcher(cmdr, journal_entry)
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Disco2 keys class."""

        CAPI_PROC: str = "__capi_processor__"
        APP: str = "__app__"
        BACKGROUND_WORKERS: str = "__background_workers__"
        CONFIGURATION: str = "__configuration__"
        DBP: str = "__database_processor__"
        DISP: str = "__dispatcher__"
        DISP_OUTPUT_QUEUE: str = "__dispatcher_output_queue__"
        DISP_OUTPUT_STOP: str = "__dispatcher_output_stop__"
        DISP_OUTPUT_THREAD: str = "__dispatcher_output_thread__"
        DISP_QUEUE: str = "__dispatcher_queue__"
        JT_LABEL: str = "__jump_to_label__"
        JUMPS_LABEL: str = "__remaining_jumps_label__"
        MASTER: str = "__master_widget__"
        SSP: str = "__screenshot_processor__"
        SS_LABEL: str = "__star_system_label__"
        SYSTEM_SEARCH_Q: str = "__system_search_queue__"
        SSysQ: str = "__starsystem_queue__"
        STATUS_PROC: str = "__status_processor__"
        VESSEL_PROC: str = "__vessel_processor__"
        WINDOW: str = "__main_window__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self, app: App, config: Configuration, master: Optional[tk.Misc] = None
    ) -> None:
        """Initialize Disco2 object.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        * config: Configuration - Configuration data structure.
        * master: Optional[tk.Misc] - Parent widget for the main dialog. Defaults to None.
        """
        # Import V2 components
        from disco2.comm.dispatcher import Dispatcher
        from disco2.comm.db_processor import DbProcessor
        from disco2.modules import ScreenshotProcessor, VesselProcessor

        # Store app reference for lazy dialog initialization
        self._set_data(
            key=self.__Keys.APP,
            value=app,
            set_default_type=App,
        )

        # Initialize configuration data structure
        self._set_data(
            key=self.__Keys.CONFIGURATION,
            value=config,
            set_default_type=Configuration,
        )

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Initialize V2 Dispatcher
        dispatcher = Dispatcher(app)
        self._set_data(
            key=self.__Keys.DISP,
            value=dispatcher,
            set_default_type=Dispatcher,
        )
        app._attach_dispatcher(
            dispatcher
        )  # Set dispatcher reference in App for internal access

        # Initialize V2 Database Processor
        # Get DB path from config or default
        # Assuming database.sqlite in plugin dir
        db_path = os.path.join(app.plugin_dir, "data", "disco2_star_system.db")
        db_processor = DbProcessor(app, db_path)

        self._set_data(
            key=self.__Keys.DBP,
            value=db_processor,
            set_default_type=DbProcessor,
        )

        # Initialize Adapters
        screenshot_processor = ScreenshotProcessor(app)
        self._set_data(
            key=self.__Keys.SSP,
            value=screenshot_processor,
            set_default_type=ScreenshotProcessor,
        )
        vessel_processor = VesselProcessor(app)
        self._set_data(
            key=self.__Keys.VESSEL_PROC,
            value=vessel_processor,
            set_default_type=VesselProcessor,
        )

        # Create dedicated queue for Dispatcher → StarSystemGui communication
        starsystem_queue = DiscoMessageQueue()
        self._set_data(
            key=self.__Keys.SSysQ,
            value=starsystem_queue,
            set_default_type=DiscoMessageQueue,
        )

        system_search_queue = DiscoMessageQueue()
        self._set_data(
            key=self.__Keys.SYSTEM_SEARCH_Q,
            value=system_search_queue,
            set_default_type=DiscoMessageQueue,
        )

        # Initialize output queue for Dispatcher to send messages to the main dialog (loose coupling)
        output_queue = DiscoMessageQueue()
        self._set_data(
            key=self.__Keys.DISP_OUTPUT_QUEUE,
            value=output_queue,
            set_default_type=DiscoMessageQueue,
        )

        # Register Queues with Dispatcher
        dispatcher.register_db_queue(db_processor.input_queue)
        dispatcher.register_screenshot_queue(screenshot_processor.input_queue)
        dispatcher.register_gui_queue(starsystem_queue)
        dispatcher.register_gui_queue(system_search_queue)
        dispatcher.register_gui_queue(output_queue)
        dispatcher.register_gui_queue(vessel_processor.input_queue)

        # Register GUI queues later when created

        # Initialize status processor
        self._set_data(
            key=self.__Keys.STATUS_PROC,
            value=StatusProcessor(app),
            set_default_type=StatusProcessor,
        )
        dispatcher.register_gui_queue(self._status_processor.input_queue)

        # Initialize CAPI diagnostic processor
        self._set_data(
            key=self.__Keys.CAPI_PROC,
            value=CapiDiagnosticProcessor(app),
            set_default_type=CapiDiagnosticProcessor,
        )

        # Start Processors
        self._db_processor.start()
        self._screenshot_processor.start()
        self._status_processor.start()
        self._vessel_processor.start()
        self._capi_processor.start()

        # Start Dispatcher last
        self._dispatcher.start()
        self.__start_output_listener()

        # Store master widget reference for lazy dialog creation
        if master is not None:
            self._set_data(
                key=self.__Keys.MASTER,
                value=master,
                set_default_type=tk.Misc,
            )

    # #[PROTECTED PROPERTIES]##############################################################
    @property
    def _db_processor(self) -> "DbProcessor":
        """Get database processor instance.

        ### Returns:
        DbProcessor - The database processor instance.

        ### Raises:
        * RuntimeError: If database processor is not initialized.
        """
        from disco2.comm.db_processor import DbProcessor

        dbp: Optional[DbProcessor] = self._get_data(self.__Keys.DBP)
        if dbp is None:
            raise Raise.error(
                "Database processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dbp

    @property
    def _dispatcher(self) -> "Dispatcher":
        """Get journal dispatcher instance.

        ### Returns:
        Dispatcher - The journal dispatcher instance.

        ### Raises:
        * RuntimeError: If journal dispatcher is not initialized.
        """
        from disco2.comm.dispatcher import Dispatcher

        dispatcher: Optional[Dispatcher] = self._get_data(self.__Keys.DISP)
        if dispatcher is None:
            raise Raise.error(
                "Journal dispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dispatcher

    @property
    def _main_dialog(self) -> Disco2MainDialog:
        """Get the main dialog instance.

        Creates the dialog on first access (lazy initialization).

        ### Returns:
        Disco2MainDialog - The main dialog instance.
        """
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=self.__Keys.WINDOW, default_value=None
        )

        # Lazy initialization - create dialog on first access
        if dialog is None:
            master = self._get_data(key=self.__Keys.MASTER, default_value=None)
            app: Optional[App] = self._get_data(key=self.__Keys.APP, default_value=None)
            screenshot_processor: "ScreenshotProcessor" = self._screenshot_processor
            starsystem_queue: MessageQueue = self._starsystem_queue
            vessel_processor: "VesselProcessor" = self._vessel_processor
            configuration: Optional[Configuration] = self._get_data(
                key=self.__Keys.CONFIGURATION, default_value=None
            )

            if app is None:
                raise Raise.error(
                    "App instance not properly initialized for dialog creation",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )
            if configuration is None:
                raise Raise.error(
                    "Configuration not properly initialized for dialog creation",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )

            dialog = Disco2MainDialog(
                master=master,
                app=app,
                screenshot_processor=screenshot_processor,
                starsystem_queue=starsystem_queue,
                system_search_queue=self._system_search_queue,
                vessel_processor=vessel_processor,
                capi_processor=self._capi_processor,
                configuration=configuration,
            )

            # Attach logger to main dialog
            if app and hasattr(app, "logging_server"):
                dialog.attach_logger(
                    server=app.logging_server, name=f"{self._c_name}.MainDialog"
                )

            self._set_data(
                key=self.__Keys.WINDOW,
                value=dialog,
                set_default_type=Disco2MainDialog,
            )
            self._status_processor.attach_dialog(dialog)

        return dialog

    @property
    def _screenshot_processor(self) -> "ScreenshotProcessor":
        """Get screenshot processor instance.

        ### Returns:
        ScreenshotProcessor - The screenshot processor instance.

        ### Raises:
        * RuntimeError: If screenshot processor is not initialized.
        """
        from disco2.modules import ScreenshotProcessor

        ssp: Optional[ScreenshotProcessor] = self._get_data(self.__Keys.SSP)
        if ssp is None:
            raise Raise.error(
                "Screenshot processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ssp

    @property
    def _starsystem_queue(self) -> MessageQueue:
        """Get star system queue for Dispatcher → StarSystemGui communication.

        ### Returns:
        MessageQueue - The star system broadcast queue instance.

        ### Raises:
        * RuntimeError: Star system queue not properly initialized.
        """
        s_sys_q: Optional[MessageQueue] = self._get_data(self.__Keys.SSysQ)
        if s_sys_q is None:
            raise Raise.error(
                "Star system queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return s_sys_q

    @property
    def _system_search_queue(self) -> MessageQueue:
        """Get the queue carrying location updates to SystemSearchGui.

        ### Returns:
        MessageQueue - The system-search location queue.

        ### Raises:
        * RuntimeError: MessageQueue was not initialized.
        """
        search_queue: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.SYSTEM_SEARCH_Q, default_value=None
        )
        if search_queue is None:
            raise Raise.error(
                "System search queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return search_queue

    @property
    def _status_processor(self) -> StatusProcessor:
        """Get status processor instance.

        ### Returns:
        StatusProcessor - The status processor instance.

        ### Raises:
        * RuntimeError: Status processor not properly initialized.
        """
        stat_proc: Optional[StatusProcessor] = self._get_data(self.__Keys.STATUS_PROC)
        if stat_proc is None:
            raise Raise.error(
                "Status processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return stat_proc

    @property
    def _vessel_processor(self) -> "VesselProcessor":
        """Get vessel processor instance.

        ### Returns:
        VesselProcessor - The vessel processor instance.

        ### Raises:
        * RuntimeError: If vessel processor is not initialized.
        """
        from disco2.modules import VesselProcessor

        proc: Optional[VesselProcessor] = self._get_data(self.__Keys.VESSEL_PROC)
        if proc is None:
            raise Raise.error(
                "Vessel processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return proc

    @property
    def _capi_processor(self) -> CapiDiagnosticProcessor:
        """Get CAPI diagnostic processor instance.

        ### Returns:
        CapiDiagnosticProcessor - The CAPI diagnostic processor instance.

        ### Raises:
        * RuntimeError: CAPI processor not properly initialized.
        """
        proc: Optional[CapiDiagnosticProcessor] = self._get_data(self.__Keys.CAPI_PROC)
        if proc is None:
            raise Raise.error(
                "CAPI diagnostic processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return proc

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __app(self) -> App:
        """Get the App instance.

        ### Returns:
        App - The application lifecycle manager instance.

        ### Raises:
        * RuntimeError: If App instance is not initialized.
        """
        app: Optional[App] = self._get_data(key=self.__Keys.APP, default_value=None)
        if app is None:
            raise Raise.error(
                "App instance not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return app

    @property
    def __jump_to_label(self) -> tk.Label:
        """Get the jump to label widget.

        ### Returns:
        tk.Label - The label widget for displaying the jump to star system.

        ### Raises:
        * RuntimeError: If jump to label is not initialized.
        """
        label: Optional[tk.Label] = self._get_data(
            key=self.__Keys.JT_LABEL, default_value=None
        )
        if label is None:
            raise Raise.error(
                "Jump to label not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return label

    @property
    def __output_queue(self) -> MessageQueue:
        """Get OutputDispatcher queue for Disco2.

        ### Returns:
        MessageQueue - Queue registered with OutputDispatcher.

        ### Raises:
        * RuntimeError: If output queue is not initialized.
        """
        queue_obj: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.DISP_OUTPUT_QUEUE, default_value=None
        )
        if queue_obj is None:
            raise Raise.error(
                "Output queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_obj

    @property
    def __output_stop_event(self) -> threading.Event:
        """Get OutputDispatcher stop event.

        ### Returns:
        threading.Event - Stop event for output listener thread.

        ### Raises:
        * RuntimeError: If stop event is not initialized.
        """
        stop_event: Optional[threading.Event] = self._get_data(
            key=self.__Keys.DISP_OUTPUT_STOP, default_value=None
        )
        if stop_event is None:
            raise Raise.error(
                "Output stop event not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return stop_event

    @property
    def __remaining_jumps_label(self) -> tk.Label:
        """Get the remaining jumps label widget.

        ### Returns:
        tk.Label - The label widget for displaying remaining route jumps.

        ### Raises:
        * RuntimeError: If remaining jumps label is not initialized.
        """
        label: Optional[tk.Label] = self._get_data(
            key=self.__Keys.JUMPS_LABEL, default_value=None
        )
        if label is None:
            raise Raise.error(
                "Remaining jumps label not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return label

    @property
    def __star_system_label(self) -> tk.Label:
        """Get the star system label widget.

        ### Returns:
        tk.Label - The label widget for displaying the current star system.

        ### Raises:
        * RuntimeError: If star system label is not initialized.
        """
        label: Optional[tk.Label] = self._get_data(
            key=self.__Keys.SS_LABEL, default_value=None
        )
        if label is None:
            raise Raise.error(
                "Star system label not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return label

    # #[PUBLIC METHODS]####################################################################
    def edmc_plugin_app(self, parent: Any) -> tk.Frame:
        """Get EDMC plugin panel.

        ### Arguments:
        * parent: Any - Parent widget (nb.Frame in EDMC, tk.Widget in tests).

        ### Returns:
        tk.Frame - Plugin panel frame.
        """
        frame = tk.Frame(parent)
        frame.columnconfigure(0, weight=0)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(0, weight=0)
        frame.rowconfigure(1, weight=0)
        frame.rowconfigure(2, weight=0)
        frame.rowconfigure(3, weight=0)

        tk.Label(frame, text="System:").grid(
            row=0, column=0, padx=1, pady=1, sticky=tk.W
        )
        tk.Label(frame, text="Jump to:").grid(
            row=1, column=0, padx=1, pady=1, sticky=tk.W
        )
        tk.Label(frame, text="Jumps left:").grid(
            row=2, column=0, padx=1, pady=1, sticky=tk.W
        )

        system_label = tk.Label(frame, text="")
        jump_to_label = tk.Label(frame, text="")
        remaining_jumps_label = tk.Label(frame, text="")

        self._set_data(
            key=self.__Keys.SS_LABEL,
            value=system_label,
            set_default_type=tk.Label,
        )

        self._set_data(
            key=self.__Keys.JT_LABEL,
            value=jump_to_label,
            set_default_type=tk.Label,
        )

        self._set_data(
            key=self.__Keys.JUMPS_LABEL,
            value=remaining_jumps_label,
            set_default_type=tk.Label,
        )

        system_label.grid(row=0, column=1, padx=1, pady=1, sticky=tk.W)
        jump_to_label.grid(row=1, column=1, padx=1, pady=1, sticky=tk.W)
        remaining_jumps_label.grid(row=2, column=1, padx=1, pady=1, sticky=tk.W)

        # Panel UI setup goes here
        button = tk.Button(
            frame,
            text="Disco 2",
            command=self.__edmc_plugin_app_action,
        )
        button.grid(row=3, column=0, columnspan=2, padx=1, pady=1, sticky=tk.EW)
        CreateToolTip(button, "Show Disco2 dialog")

        if theme:
            theme.update(frame)
        return frame

    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Dispatch journal events to background processor.

        Non-blocking method that queues journal events for processing by
        the Dispatcher worker thread. This ensures the EDMC main
        thread remains responsive while journal events are processed.

        This method should be called from EDMC's journal_entry() callback
        to forward journal events to the plugin's processing pipeline.

        ### Arguments:
        * cmdr: str - The current commander name.
        * journal: Dict[str, Any] - The journal event data dictionary.
        """
        dispatcher: "Dispatcher" = self._dispatcher
        dispatcher.journal_dispatcher(cmdr, journal)

    def capi_dispatcher(
        self, event: str, data: Dict[str, Any], is_beta: bool = False
    ) -> None:
        """Dispatch CAPI data to the diagnostic processor.

        Non-blocking method that queues CAPI data received from EDMC's
        capi_fleetcarrier() or cmdr_data() callbacks for diagnostic logging.

        ### Arguments:
        * event: str - Event identifier, use EDCapiEventNames constants.
        * data: Dict[str, Any] - The raw CAPI data payload.
        * is_beta: bool - True if the game is running in beta mode. Defaults to False.
        """
        msg = CapiDataMessage(event=event, data=data, is_beta=is_beta)
        self._capi_processor.input_queue.put(msg)

    def refresh_screenshot_converter(self) -> None:
        """Refresh screenshot converter configuration and GUI.

        Should be called when screenshot converter configuration changes
        (e.g., from prefs_changed callback). Only refreshes if dialog exists.
        """
        # Check if dialog exists (lazy initialization - might not exist yet)
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=self.__Keys.WINDOW, default_value=None
        )
        if dialog is None:
            # Dialog doesn't exist yet, nothing to refresh
            return

        if isinstance(dialog, Disco2MainDialog):
            # Access PicConverter using the dialog's _Keys
            try:
                # Import _Keys from dialogs module
                from disco2.keys import DialogKeys

                pic_converter: Optional[PicConverter] = dialog._get_data(
                    key=DialogKeys.PIC_CONVERTER, default_value=None
                )
                if pic_converter is not None:
                    pic_converter.reload_config()
                    self.logger.message_debug = (
                        "Screenshot converter configuration refreshed"
                    )
            except Exception as exc:
                self.logger.message_warning = (
                    f"Failed to refresh screenshot converter: {exc}"
                )

    def set_master_widget(self, master: tk.Misc) -> None:
        """Store master widget reference for dialog creation.

        This method should be called from plugin_app() to provide the parent
        widget reference needed for lazy dialog initialization.

        ### Arguments:
        * master: tk.Misc - Parent widget (typically EDMC main window).
        """
        self._set_data(
            key=self.__Keys.MASTER,
            value=master,
            set_default_type=tk.Misc,
        )

    def stop(self) -> None:
        """Stop the Disco2 plugin.

        Cleanly shuts down journal dispatcher, database processor, screenshot processor,
        and star system processor, ensuring all pending operations are completed.
        """
        self.logger.message_info = "Stopping Disco2 plugin"

        # close main dialog if open (only if already created)
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=self.__Keys.WINDOW, default_value=None
        )
        if dialog:
            self._status_processor.detach_dialog()
            dialog.hide()
            dialog.close()

        # Stop journal dispatcher and database processor
        self._dispatcher.stop()
        self.__stop_output_listener()
        time.sleep(0.2)  # Allow dispatcher to stop

        # Stop screenshot processor
        self._screenshot_processor.stop()
        time.sleep(0.2)  # Allow screenshot processor to stop

        # Stop vessel processor
        self._vessel_processor.stop()
        time.sleep(0.2)  # Allow vessel processor to stop

        # Stop status processor
        self._status_processor.stop()
        time.sleep(0.2)  # Allow status processor to stop

        # Stop CAPI diagnostic processor
        self._capi_processor.stop()
        time.sleep(0.2)  # Allow CAPI processor to stop

        # Stop database processor
        self._db_processor.stop()
        time.sleep(0.2)  # Allow database processor to stop

        self.logger.message_info = "Disco2 plugin stopped"

    # #[PRIVATE METHODS]###################################################################
    def __edmc_plugin_app_action(self) -> None:
        """Get EDMC plugin app action.

        ### Returns:
        None - Placeholder for EDMC plugin app method.
        """
        self.logger.message_info = "EDMC plugin app action invoked"
        self._main_dialog.show()

    def __enrich_star_system_from_db(self, star_system: StarSystemData) -> None:
        """Enrich StarSystemData object with data from database.

        Queries database for star_class, body_count, and scanned_body_count
        using system_address as identifier. Updates StarSystemData properties
        with retrieved data.

        ### Arguments:
        * star_system: StarSystemData - The star system object to enrich.
        """
        from disco2.comm.messages import DbQueryMessage, DbResponseMessage

        # Skip if no system_address
        if star_system.system_address is None:
            self.logger.message_debug = "Cannot enrich: system_address is None"
            return

        # Create reply queue
        reply_queue: MessageQueue = MessageQueue()

        # Build query
        query = DbQueryMessage(
            query_object={
                "type": "system_enrichment",
                "system_address": star_system.system_address,
            },
            reply_queue=reply_queue,
        )

        # Send to DbProcessor
        self._dispatcher.input_dispatcher.input_queue.put(query)

        # Wait for response with timeout
        try:
            response: DbResponseMessage = reply_queue.get(timeout=3.0)

            if response.status == ResponseDbQueryStatusKeys.OK and response.data:
                # Update star_system with DB data
                data: Optional[Union[Dict[str, Any], List]] = response.data
                if not data:
                    self.logger.message_debug = (
                        "No DB data found for system_address "
                        f"{star_system.system_address}"
                    )
                    raise Empty()
                if isinstance(data, List):
                    self.logger.message_warning = (
                        "Unexpected list data for system_address "
                        f"{star_system.system_address}"
                    )
                    raise Empty()  # No data found for system_address

                if data.get("star_class") is not None:
                    star_system.star_class = data["star_class"]

                if data.get("body_count") is not None:
                    star_system.body_count = data["body_count"]

                if data.get("scanned_body_count") is not None:
                    star_system.scanned_body_count = data["scanned_body_count"]

                self.logger.message_debug = (
                    f"Enriched {star_system.star_system}: "
                    f"star_class={star_system.star_class}, "
                    f"body_count={star_system.body_count}, "
                    f"scanned={star_system.scanned_body_count}"
                )
                # update UI with enriched data
                self.__update_location(star_system)
            elif response.status == ResponseDbQueryStatusKeys.ERROR:
                self.logger.message_warning = (
                    f"DB enrichment failed: {response.error_msg}"
                )
            else:
                self.logger.message_debug = (
                    f"No DB data found for system_address {star_system.system_address}"
                )

        except Empty:
            self.logger.message_warning = (
                f"DB enrichment timeout for system {star_system.star_system}"
            )

    def __output_listener(self) -> None:
        """Worker thread for OutputDispatcher messages."""
        from disco2.comm.messages import DiscoMessage, GuiUpdateMessage, ScanMessage

        stop_event: threading.Event = self.__output_stop_event
        queue_obj: MessageQueue = self.__output_queue

        self.logger.message_info = "Output listener started"
        while not stop_event.is_set():
            try:
                msg: DiscoMessage = queue_obj.get(timeout=0.2)
            except Empty:
                continue

            if isinstance(msg, LocationMessage):
                star_system: Union[CurrentStarSystem, JumpToStarSystem] = (
                    msg.star_system
                )

                # Enrich with DB data if it's JumpToStarSystem or CurrentStarSystem
                if isinstance(star_system, (JumpToStarSystem, CurrentStarSystem)):
                    self.__enrich_star_system_from_db(star_system)

                self.logger.message_debug = f"Output LocationMessage received for system: {star_system.star_system}"
                self.__update_location(star_system)
            elif isinstance(msg, ScanMessage):
                self.logger.message_debug = (
                    f"Output ScanMessage received for system: {msg.star_system}"
                )
                # For now, we just log the scan message. In the future, we could
                # update the UI with scan progress or results.
                if (
                    msg.star_system
                    and msg.star_system == self.current_star_system.star_system
                ):
                    self.logger.message_debug = (
                        f"ScanMessage is for current system: {msg.star_system}"
                    )
                    requested_system: CurrentStarSystem = copy.deepcopy(
                        self.current_star_system
                    )
                    self.__enrich_star_system_from_db(requested_system)
                    self.__update_location(requested_system)
            else:
                self.logger.message_debug = (
                    f"Output message received: {type(msg).__name__}"
                )

        self.logger.message_info = "Output listener stopped"

    def __start_output_listener(self) -> None:
        """Initialize and start the output listener thread."""
        stop_event = threading.Event()
        self._set_data(
            key=self.__Keys.DISP_OUTPUT_STOP,
            value=stop_event,
            set_default_type=threading.Event,
        )
        thread = threading.Thread(
            target=self.__output_listener, name="OutputListener", daemon=True
        )
        self._set_data(
            key=self.__Keys.DISP_OUTPUT_THREAD,
            value=thread,
            set_default_type=threading.Thread,
        )
        thread.start()

    def __stop_output_listener(self) -> None:
        """Stop the output listener thread."""
        stop_event: Optional[threading.Event] = self._get_data(
            key=self.__Keys.DISP_OUTPUT_STOP, default_value=None
        )
        if stop_event:
            stop_event.set()

        thread: Optional[threading.Thread] = self._get_data(
            key=self.__Keys.DISP_OUTPUT_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            thread.join(timeout=1.0)

    def __update_location(self, location: StarSystemData) -> None:
        """Update location labels in the GUI.

        ### Arguments:
        * location: StarSystemData - The current star system data structure.
        """
        if location is None:
            return

        # Check if labels are initialized (lazy initialization - might not exist yet in unit tests)
        try:
            star_system_label: tk.Label = self.__star_system_label
            jump_to_label: tk.Label = self.__jump_to_label
            remaining_jumps_label: tk.Label = self.__remaining_jumps_label
        except RuntimeError:
            self.logger.message_debug = (
                "Location labels not initialized yet, skipping update"
            )
            return

        # get prefix
        prefix: str = ""
        # Scoopable star systems get a fuel-pump prefix to stand out in the UI.
        if location.is_fuel_scoopable:
            prefix = f"⛽{prefix}"
        else:
            prefix = ""

        # get suffix
        suffix: str = ""
        body_count = "??"
        scanned_body_count = "??"
        if location.body_count is not None:
            body_count = str(location.body_count)
        if location.scanned_body_count is not None:
            scanned_body_count = str(location.scanned_body_count)
        suffix = f"[{scanned_body_count}/{body_count}]"

        if isinstance(location, CurrentStarSystem):
            self.current_star_system = location
            name: str = location.star_system if location.star_system else ""
            if name:
                self.__star_system_label.config(text=f"{prefix} {name} {suffix}")
            else:
                self.__star_system_label.config(text="")
        elif isinstance(location, JumpToStarSystem):
            self.jump_to_star_system = location
            name: str = location.star_system if location.star_system else ""
            if name:
                self.__jump_to_label.config(text=f"{prefix} {name} {suffix}")
            else:
                self.__jump_to_label.config(text="")
            remaining_jumps_label.config(
                text=(
                    ""
                    if location.remaining_jumps_in_route is None
                    else str(location.remaining_jumps_in_route)
                )
            )


# #[EOF]###############################################################################
