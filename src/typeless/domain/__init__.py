"""Modelo de dominio independiente de la interfaz y de Windows."""

from typeless.domain.session import (
    CaptureMode,
    CaptureSession,
    EmptyCaptureError,
    InvalidTransitionError,
    SessionState,
)

__all__ = [
    "CaptureMode",
    "CaptureSession",
    "EmptyCaptureError",
    "InvalidTransitionError",
    "SessionState",
]

