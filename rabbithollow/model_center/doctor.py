import platform
import shutil
import sys
from pathlib import Path
from .schemas import Diagnostic, HardwareProfile

class ModelDoctor:
    """MVP diagnostika je pouze read-only; automatické opravy přijdou po runtime testech."""
    def __init__(self, models_dir: Path):
        self.models_dir = models_dir

    def hardware(self) -> HardwareProfile:
        anchor = self.models_dir
        while not anchor.exists() and anchor != anchor.parent:
            anchor = anchor.parent
        usage = shutil.disk_usage(anchor)
        ram = None
        try:
            import os
            if hasattr(os, "sysconf"):
                ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        except (ValueError, OSError, AttributeError):
            pass
        return HardwareProfile(os=platform.platform(), python=sys.version.split()[0], ram_bytes=ram,
                               free_disk_bytes=usage.free, detected_backends=[])

    def inspect_model(self, model_dir: Path) -> list[Diagnostic]:
        if not model_dir.exists():
            return [Diagnostic(code="MODEL_MISSING", severity="error", message="Model není nainstalovaný.")]
        if not (model_dir / ".rabbithollow-model.json").is_file():
            return [Diagnostic(code="INSTALL_MARKER_MISSING", severity="warning", message="Chybí manifest instalace; nelze potvrdit původ ani verzi.")]
        files = [p for p in model_dir.rglob("*") if p.is_file() and not p.name.startswith(".")]
        if not files:
            return [Diagnostic(code="MODEL_EMPTY", severity="error", message="Adresář modelu neobsahuje soubory.")]
        return [Diagnostic(code="DOWNLOAD_PRESENT", severity="info", message="Soubory jsou přítomné; runtime a inference je nutné otestovat.")]
