from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Index, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.enums import NotificationChannel, NotificationStatus, check_in


class Notification(Base):
    """One row per (message, channel). The worker (Phase 4) picks rows that are due."""
    __tablename__ = "notifications"
    __table_args__ = (
        check_in("channel", NotificationChannel, "channel_valid"),
        check_in("status", NotificationStatus, "status_valid"),
        Index("ix_notifications_due", "status", "scheduled_for"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    consultation_id: Mapped[Optional[int]] = mapped_column(ForeignKey("consultations.id", ondelete="SET NULL"))
    notification_type: Mapped[str] = mapped_column(String(40))  # follow_up_reminder, missed_appointment...
    channel: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(200))
    body: Mapped[str] = mapped_column(Text)
    scheduled_for: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default=NotificationStatus.SCHEDULED.value,
                                        server_default=NotificationStatus.SCHEDULED.value)
    retry_count: Mapped[int] = mapped_column(default=0, server_default="0")
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class NotificationLog(Base):
    """Every delivery attempt, for delivery-status tracking and retries."""
    __tablename__ = "notification_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    notification_id: Mapped[int] = mapped_column(ForeignKey("notifications.id", ondelete="CASCADE"), index=True)
    attempt_no: Mapped[int] = mapped_column(default=1, server_default="1")
    status: Mapped[str] = mapped_column(String(20))
    provider_response: Mapped[Optional[dict]] = mapped_column(JSON)
    attempted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
