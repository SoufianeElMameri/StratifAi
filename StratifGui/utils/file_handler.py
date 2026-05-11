import os
from tkinter import filedialog

# open file picker and return full path and file name
def select_file():
    try:
        file_path = filedialog.askopenfilename(
            title="Select Signal File",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx *.xls")
            ]
        )

        # user closed the picker
        if not file_path:
            return None, None, "No file selected"

        file_name = os.path.basename(file_path)
        return file_path, file_name, "File selected successfully"
    except Exception as error:
        return None, None, f"File selection failed: {error}"