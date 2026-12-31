import pyfiglet
import zipfile
from typing import Annotated, Optional
from textual.app import App, ComposeResult
from textual.containers import Vertical, Center
from textual.widgets import Header, Footer, Static, ProgressBar
from textual.worker import get_current_worker
from textual import work
from helper import gen_binding
from pathlib import Path
from time import sleep

def run(input: str, output: str):
    class UnzipApp(App):
        CSS = """
            Screen {
                background: rgb(10, 10, 10);
            }
            #box_princ {
                margin: 2 4;
                height: 1fr;
                width: 100%;
                border: round white;
                align: center middle;
            }
            #banner, #status, ProgressBar, ProgressBar > * {
                background: transparent;
            }
            #banner {
                width: auto;
            }
            ProgressBar {
                width: auto;
                height: 3;
                margin: 1 0;
            }
            #status {
                width: 60;
                height: 2;
                text-align: center;
                text-overflow: ellipsis;
            }
        """

        BINDINGS = [
            gen_binding("ctrl+q", "quit", "Quit program"),
        ]

        def __init__(self, input: str, output: str):
            super().__init__()
            self.input = input
            self.output = output

        def on_mount(self) -> None:
            self.unzip_file()
        
        def compose(self) -> ComposeResult:
            banner = pyfiglet.figlet_format("UNZIP", font="standard", direction="left-to-right").strip("\n")
            yield Header()
            with Vertical(id="box_princ"):
                with Center():
                    yield Static(banner, id="banner")
                with Center():
                    yield ProgressBar(total=None, show_eta=False, id="progress")
                with Center():
                    yield Static("Starting...", id="status")
            yield Footer()

        @work(thread=True, exclusive=True)
        def unzip_file(self):
            worker = get_current_worker()
            progressbar = self.query_one("#progress", ProgressBar)
            status = self.query_one("#status", Static)

            if Path(self.input).is_file():
                with zipfile.ZipFile(self.input, "r") as zf:
                    files = [info for info in zf.infolist() if not info.is_dir()]
                    total = len(files)

                    self.call_from_thread(progressbar.update, total=total, progress=0)

                    for i, info in enumerate(files, start=1):
                        if worker.is_cancelled:
                            return
                        self.call_from_thread(progressbar.update, progress=i)
                        self.call_from_thread(status.update, f"Processing:\n{info.filename}")
                        zf.extract(info, path=self.output)

                self.call_from_thread(status.update, f"[bold green]Done![/] Extracted {total} files.")
                sleep(2)
                for seconds_left in range(5, 0, -1):
                    if worker.is_cancelled:
                        return
                    self.call_from_thread(
                        status.update,
                        f"[bold][green]Exiting[/] in {seconds_left} seconds[/]."
                    )
                    sleep(1)
                
                if not worker.is_cancelled:
                    self.call_from_thread(self.exit)

            else:
                self.call_from_thread(setattr, progressbar, "display", False)
                self.call_from_thread(
                    status.update,
                    "[bold red]Error: [/]the file[bold] don't exist[/] or [bold]isn't a file[/]. Please insert a valid file."
                )

    UnzipApp(input=input, output=output).run()
