from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
from src.etl import process_file

import logging
logger = logging.getLogger(__name__)

class InputHandler(FileSystemEventHandler):
    def on_created(self, event):
        path = Path(event.src_path)
        logger.info(f"Arquivo detectado: {path.name}")
        if path.suffix in [".csv", ".xlsx"]:
            process_file(path)

def start_watching(input_dir: Path):
    observer = Observer()
    observer.schedule(InputHandler(), input_dir, recursive=False)
    observer.start()
    logger.info("Monitorando Pasta")

    try:
        observer.join()
    except KeyboardInterrupt:
        logger.info("Encerrando monitoramento...")
        observer.stop()
        observer.join()