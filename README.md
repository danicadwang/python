# Ottawa Housing Market Analysis
Danica Wang | MTH1WE | Warm Earth theme

## Run on Windows or macOS
1. Extract the ZIP and open the OttawaHousingTkinter folder in VS Code.
2. In a terminal run `python3 -m pip install -r requirements.txt`.
3. Run `python3 app.py` (on macOS use `python3` if necessary).
4. The desktop window opens. Choose one of eight pages from the left menu.
   Change the dropdowns or input fields and click the calculation button.
   Scroll the page to see all the graphs. Long text reports scroll inside their text box.
5. On Conclusion, write your own answers and click Save my findings before leaving the page.

Tkinter is included with most official Python installations. Run `python -m tkinter` to test it. On Linux you may need your distribution's python3-tk package.
Matplotlib depends on NumPy internally, but this program has no direct NumPy, Pandas or Streamlit imports.

All charts and results are calculated from the two included CSV files. DataSource.md contains original references. The program uses benchmark prices, not average sale prices. Correlation does not prove causation; predictions are illustrations, not guarantees. Mortgage costs exclude taxes, insurance and maintenance.

## Learning guide
The first half of app.py contains ordinary Python calculations and graph functions. The second half builds the Tkinter interface. Study the math functions first, then the GUI. Danica should write and verify her own analysis; this is a reference implementation for the Data Management part of the ISU.
