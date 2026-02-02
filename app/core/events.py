"""Event bus for publish/subscribe communication."""

import logging
from dataclasses import dataclass
from typing import Callable, Dict, List, Type, TypeVar
from weakref import WeakSet

from PySide6.QtCore import QObject

logger = logging.getLogger(__name__)

E = TypeVar("E")


@dataclass(frozen=True)
class Event:
    """Base class for all events.

    Usage:
        @dataclass(frozen=True)
        class DocumentOpened(Event):
            path: str
            content: str
    """

    pass


@dataclass(frozen=True)
class ActivityBarItemClicked(Event):
    """Event emitted when an ActivityBar item is clicked.

    Attributes:
        item_id: The ID of the clicked item
    """

    item_id: str


@dataclass(frozen=True)
class StatusBarItemClicked(Event):
    """Event emitted when a StatusBar item is clicked.

    Attributes:
        item_id: The ID of the clicked item
    """

    item_id: str


class EventBus:
    """Type-safe publish/subscribe event bus.

    Usage:
        # Subscribe to events
        unsub = event_bus.subscribe(DocumentOpened, self._on_document_opened)

        # Publish events
        event_bus.publish(DocumentOpened(path="/path/to/doc", content="..."))

        # Unsubscribe
        unsub()
    """

    def __init__(self) -> None:
        self._handlers: Dict[type, List[Callable]] = {}
        self._weak_handlers: Dict[type, WeakSet] = {}

    def subscribe(
        self,
        event_type: Type[E],
        handler: Callable[[E], None],
        *,
        weak: bool = False,
    ) -> Callable[[], None]:
        """Subscribe to an event type.

        Args:
            event_type: The event class to subscribe to
            handler: Callback function
            weak: If True, use weak reference (auto-cleanup)

        Returns:
            Unsubscribe function
        """
        if weak:
            if event_type not in self._weak_handlers:
                self._weak_handlers[event_type] = WeakSet()
            self._weak_handlers[event_type].add(handler)
        else:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)

        def unsubscribe() -> None:
            if weak:
                self._weak_handlers[event_type].discard(handler)
            else:
                if event_type in self._handlers:
                    try:
                        self._handlers[event_type].remove(handler)
                    except ValueError:
                        pass

        return unsubscribe

    def publish(self, event: Event) -> None:
        """Publish an event to all subscribers.

        Args:
            event: The event instance to publish
        """
        event_type = type(event)

        # Strong handlers
        for handler in self._handlers.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                logger.exception(f"Event handler error: {e}")

        # Weak handlers
        for handler in self._weak_handlers.get(event_type, WeakSet()):
            try:
                handler(event)
            except Exception as e:
                logger.exception(f"Event handler error: {e}")

    def scoped(self, owner: QObject) -> "ScopedEventBus":
        """Create a scoped event bus that auto-cleans on owner destruction.

        Args:
            owner: QObject that owns this scope

        Returns:
            Scoped event bus
        """
        return ScopedEventBus(self, owner)


class ScopedEventBus:
    """Event bus scope that auto-unsubscribes when owner is destroyed.

    Usage:
        # In a QWidget or QObject subclass
        scoped = event_bus.scoped(self)
        scoped.subscribe(DocumentOpened, self._on_document_opened)
        # Automatically unsubscribes when self is destroyed
    """

    def __init__(self, bus: EventBus, owner: QObject):
        self._bus = bus
        self._unsubscribers: List[Callable] = []
        owner.destroyed.connect(self._cleanup)

    def subscribe(
        self, event_type: Type[E], handler: Callable[[E], None]
    ) -> Callable[[], None]:
        """Subscribe to an event.

        Args:
            event_type: The event class to subscribe to
            handler: Callback function

        Returns:
            Unsubscribe function
        """
        unsub = self._bus.subscribe(event_type, handler)
        self._unsubscribers.append(unsub)
        return unsub

    def _cleanup(self) -> None:
        """Clean up all subscriptions."""
        for unsub in self._unsubscribers:
            unsub()
        self._unsubscribers.clear()
