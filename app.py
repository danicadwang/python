"""Ottawa Housing Market Analysis | Danica Wang | MTH1WE.
Run with: python app.py
Only Matplotlib needs to be installed. Tkinter provides the desktop interface.
"""
import csv
import re
import webbrowser
import math
import statistics as stats
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
from contextlib import redirect_stdout
from io import StringIO
from matplotlib import rcParams
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parent
BROWN, CLAY, SAGE, CREAM, BEIGE = '#79513F', '#C08063', '#879B76', '#FFFCF8', '#F8F0E6'
BUTTON_TEXT, MENU_SELECTED = '#3F3F3F', '#C8AE98'
rcParams.update({'figure.facecolor': BEIGE, 'axes.facecolor': CREAM,
                     'text.color': BROWN, 'axes.labelcolor': BROWN,
                     'axes.titlecolor': BROWN, 'xtick.color': BROWN, 'ytick.color': BROWN})
HOUSES = ['Composite', 'Single_Family', 'Townhouse', 'Apartment', 'One_Storey', 'Two_Storey']
QUESTIONS = [
    'How have Ottawa housing prices changed over time?',
    'Which housing type is cheapest and has the least price variation?',
    'Which economic indicator has the strongest correlation with prices?',
    'Is there a delay between indicator changes and housing price changes?',
    'What might future housing prices be if historical trends continue?',
    'When would a homebuyer have paid the least each month for a mortgage?']

# Dates are stored as integer month numbers, so a delay of 3 means 3 calendar months.
def month_number(date):
    return date.year * 12 + date.month - 1

def date_label(month):
    return datetime(month // 12, month % 12 + 1, 1).strftime('%b %Y')

def year_number(month):
    return month / 12

def load_csv(filename, date_column, date_format):
    data = {}
    with (ROOT / filename).open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            try:
                month = month_number(datetime.strptime(row[date_column], date_format))
            except (ValueError, TypeError):
                continue
            values = {}
            for key, value in row.items():
                if key == date_column or key is None:
                    continue
                try:
                    number = float(value)
                    if math.isfinite(number):
                        values[key] = number
                except (ValueError, TypeError):
                    pass  # Missing values stay missing, not zero.
            data[month] = values
    return dict(sorted(data.items()))

housing = load_csv('AverageHousePrice_Seasonally_Adjusted.csv', 'Date', '%b %Y')
economy = load_csv('homestrend-combined-market-view.csv', 'PERIOD', "%b '%y")
INDICATORS = list(next(iter(economy.values())).keys())
# Include columns missing from the first row as well.
for row in economy.values():
    for key in row:
        if key not in INDICATORS:
            INDICATORS.append(key)


def money(value):
    return f'${value:,.0f}'

def prices(name):
    key = name + '_Benchmark_SA'
    return {m: row[key] for m, row in housing.items() if key in row}

def explain(understanding, analysis):
    print('\nMY UNDERSTANDING\n' + understanding)
    print('\nMY ANALYSIS\n' + analysis)

def chart(title, x, y):
    fig = Figure(figsize=(8, 4.3), dpi=100)
    ax = fig.add_subplot(111)
    ax.set(title=title, xlabel=x, ylabel=y)
    ax.grid(alpha=.2)
    ax.set_axisbelow(True)
    return fig, ax

figures = []

def show(fig):
    fig.tight_layout()
    figures.append(fig)  # The GUI embeds these graphs below the results.

def dollars(ax):
    ax.yaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))

def paired(data, indicator):
    x, y = [], []
    for month in data:
        if month in economy and indicator in economy[month]:
            x.append(economy[month][indicator])
            y.append(data[month])
    return x, y

# Least-squares slope and intercept, written using ordinary Python arithmetic.
def regression(x, y):
    mean_x, mean_y = stats.mean(x), stats.mean(y)
    numerator = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    denominator = sum((a - mean_x)**2 for a in x)
    slope = numerator / denominator
    return slope, mean_y - slope * mean_x

def correlation(x, y):
    if len(x) < 2 or min(x) == max(x) or min(y) == max(y):
        return None
    return stats.correlation(x, y)


def introduction():
    print('This project is part of my ISU math assignment. My goal is to understand how housing prices in Ottawa have changed over the years and explore the factors that may influence these changes. I use real housing data and economic indicators, such as interest rates, oil prices, unemployment rates, inflation, population growth, and household income, to compare different types of homes and identify patterns in the housing market.\n\nMy Python program helps me calculate statistics, create graphs, analyze relationships between different variables, and estimate possible future housing prices. I also want to understand how changes in house prices and mortgage rates affect monthly mortgage payments and housing affordability.\n\nThrough this project, I hope to improve my mathematical and programming skills while learning how mathematics can be applied to real-world problems.')
    for i, q in enumerate(QUESTIONS, 1):
        print(f'{i}. {q}')
    print('Math: statistics, graphs, correlation, regression and predictions.')


def data_sources():
    # Prefer the highest numbered version, then the original filename.
    versions = []
    for path in ROOT.glob('DataSource*.md'):
        match = re.fullmatch(r'DataSource\s*\((\d+)\)\.md', path.name, re.IGNORECASE)
        if match and path.is_file():
            versions.append((int(match.group(1)), path))
    if versions:
        path = max(versions, key=lambda item: item[0])[1]
    else:
        path = ROOT / 'DataSource.md'
    if not path.is_file():
        raise FileNotFoundError('Put DataSource.md or DataSource(5).md beside app.py.')
    return path.read_text(encoding='utf-8-sig')


def market_trends(name):
    data = prices(name)
    x, y = list(data), list(data.values())
    change = (y[-1] - y[0]) / y[0] * 100
    peak = max(data, key=data.get)
    explain('A line graph shows how values change over time.',
            f'From {date_label(x[0])} to {date_label(x[-1])}, prices changed from {money(y[0])} to {money(y[-1])} ({change:.2f}%). Highest price: {money(data[peak])} in {date_label(peak)}.')
    fig, ax = chart(name + ' benchmark price', 'Year', 'Price (CAD)')
    ax.plot([year_number(m) for m in x], y, color=CLAY)
    dollars(ax)
    show(fig)


def housing_comparison(name):
    y = list(prices(name).values())
    q1, _, q3 = stats.quantiles(y, n=4, method='inclusive')
    iqr = q3 - q1
    modes = stats.multimode(y)
    mode = 'No repeated values' if y.count(modes[0]) == 1 else ', '.join(map(money, modes))
    for label, value in [('Mean', stats.mean(y)), ('Median', stats.median(y)), ('Minimum', min(y)), ('Maximum', max(y)), ('Range', max(y)-min(y)), ('Q1', q1), ('Q3', q3), ('IQR', iqr)]:
        print(f'{label}: {money(value)}')
    print('Mode:', mode)
    print('Potential outliers:', sum(v < q1-1.5*iqr or v > q3+1.5*iqr for v in y))
    types = ['Single_Family', 'Townhouse', 'Apartment']
    latest = {n: list(prices(n).values())[-1] for n in HOUSES if n != 'Composite'}
    cheapest = min(latest, key=latest.get)
    explain('Mean and median describe typical prices. Q1 is the first quartile: about 25% of the values are at or below it. Q3 is the third quartile: about 75% are at or below it. IQR = Q3 - Q1 and measures the spread of the middle 50% of values.',
            f'{name}: mean {money(stats.mean(y))}, median {money(stats.median(y))}, IQR {money(iqr)}. {cheapest} has the lowest latest price ({money(latest[cheapest])}).')
    fig, ax = chart('Housing comparison: modified box plots', 'Housing type', 'Price (CAD)')
    ax.boxplot([list(prices(n).values()) for n in types], patch_artist=True,
               boxprops={'facecolor': SAGE}, medianprops={'color': BROWN})
    ax.set_xticks(range(1, len(types)+1), types)
    dollars(ax)
    show(fig)
    fig, ax = chart('Latest benchmark prices', 'Price (CAD)', 'Housing type')
    ax.barh(list(latest), list(latest.values()), color=CLAY)
    ax.xaxis.set_major_formatter(StrMethodFormatter('${x:,.0f}'))
    show(fig)


def economic_indicators(name):
    data = prices(name)
    ranking = []
    for key in INDICATORS:
        x, y = paired(data, key)
        r = correlation(x, y)
        if r is not None:
            ranking.append((key, r, len(x)))
    ranking.sort(key=lambda row: abs(row[1]), reverse=True)
    if not ranking:
        return

    fig, ax = chart('Correlation ranking', 'Pearson r', 'Indicator')
    ax.barh([v[0] for v in ranking[::-1]], [v[1] for v in ranking[::-1]], color=CLAY)
    ax.set_xlim(-1, 1)
    ax.axvline(0, color=BROWN)
    show(fig)
    return ranking


def time_lag(name, key):
    data = prices(name)
    # Compare monthly changes, not price levels. Missing months are skipped.
    changes = {}
    for t in economy:
        if t-1 in economy and key in economy[t] and key in economy[t-1]:
            changes[t] = economy[t][key] - economy[t-1][key]
    price_changes = {t: (data[t]/data[t-1]-1)*100 for t in data if t-1 in data and data[t-1] != 0}
    results = []
    for lag in [0, 3, 6, 9, 12]:
        pairs = [(v, price_changes[t+lag]) for t, v in changes.items() if t+lag in price_changes and t in data and t-1 in data]
        x = [p[0] for p in pairs]
        y = [p[1] for p in pairs]
        r = correlation(x, y)
        if r is not None:
            results.append((lag, r))
            print(f'{lag:2} months: r = {r:+.3f}, n = {len(pairs)}')
    if not results:
        print('Not enough variable data.'); return
    best = max(results, key=lambda v: abs(v[1]))
    explain('A time lag compares a change this month with a change several months later. The letter r is the correlation coefficient, from -1 to +1. A negative r means the variables tend to move in opposite directions; a positive r means they tend to move together. Values near zero show little linear relationship. The letter n is the number of matched monthly pairs used in the calculation. Longer delays or missing values can reduce n.',
            f'The strongest tested delay is {best[0]} months (r = {best[1]:.3f}). This is not a proven causal delay or a prediction of the lowest price.')
    if key == '5YR MORTGAGE %':
        rates = {t: economy[t][key] for t in data if t in economy and key in economy[t]}
        if rates:
            peak = max(rates, key=rates.get)
            after = {t: data[t] for t in data if peak < t <= peak+12}
            if after:
                low = min(after, key=after.get)
                print(f'First highest observed rate: {rates[peak]:.2f}% in {date_label(peak)}.')
                print(f'Lowest price in following available 12 months: {money(after[low])}, {low-peak} months later ({date_label(low)}).')
                print('One historical episode only.', 'Incomplete follow-up.' if len(after)<12 else '')
    fig, ax = chart('Indicator changes vs. later price changes', 'Delay (months)', 'Pearson r')
    ax.bar([v[0] for v in results], [v[1] for v in results], color=[BROWN if v==best else CLAY for v in results])
    ax.set_xticks([0,3,6,9,12]); ax.set_ylim(-1,1); ax.axhline(0,color=BROWN)
    show(fig)


def mortgage(price, rate, down, years):
    principal = price * (1 - down/100)
    r = (1 + rate/200)**(1/6) - 1
    n = years * 12
    return principal/n if r == 0 else principal*r/(1-(1+r)**(-n))


def prediction(name, model, year, down, rate, years):
    data = prices(name)
    start = min(data)
    x = [(t-start)/12 for t in data]
    y = list(data.values())
    if model == 'Linear':
        m, b = regression(x, y)
        def predict(t): return m*t+b
        print(f'y = {m:,.2f}x {b:+,.2f}')
    else:
        m, b = regression(x, [math.log(v) for v in y])
        def predict(t): return math.exp(m*t+b)
        print(f'y = {math.exp(b):,.2f} × {math.exp(m):.5f}^x')
        print(f'Annual growth: {(math.exp(m)-1)*100:.2f}%')
    target = (year*12-start)/12
    print(f'Estimate for January {year}: {money(predict(target))}')
    print('Interpolation' if min(x)<=target<=max(x) else 'Extrapolation')
    explain('Linear growth adds a fixed amount; exponential growth multiplies by a fixed factor.', 'The model assumes historical trends continue. It cannot guarantee future prices or identify the best time to buy.')
    fig, ax = chart('Housing prices, mortgage payments and rates', 'Year', 'Benchmark price (CAD)')
    dates = [year_number(t) for t in data]
    ax.plot(dates, y, color=CLAY, label='Historical')
    ax.plot(dates, [predict(t) for t in x], color=SAGE, label='Fitted model')
    if target > max(x):
        future = [max(x)+(target-max(x))*i/60 for i in range(61)]
        ax.plot([year_number(start)+t for t in future], [predict(t) for t in future], '--', color=SAGE, label='Extrapolation')
    ax.scatter([year], [predict(target)], color=BROWN, label='Estimate')
    dollars(ax)
    print('\nMortgage affordability (illustration)')
    key = '5YR MORTGAGE %'
    price = y[-1]
    print('Latest benchmark:', money(price), '| Down payment:', money(price*down/100))
    print('Estimated monthly payment:', money(mortgage(price,rate,down,years)))
    history = {t: mortgage(data[t],economy[t][key],down,years) for t in data if t in economy and key in economy[t]}
    if history:
        low = min(history, key=history.get)
        print('Lowest historical estimated payment:', money(history[low]), 'in', date_label(low))
        payment_ax = ax.twinx()
        payment_ax.plot([year_number(t) for t in history], list(history.values()),
                        color=BROWN, linestyle=':', linewidth=2, label='Monthly mortgage payment')
        payment_ax.set_ylabel('Monthly mortgage payment (CAD)')
        dollars(payment_ax)
        # Mortgage rates have their own scale because they are percentages.
        rate_ax = ax.twinx()
        rate_ax.spines['right'].set_position(('outward', 65))
        rate_color = '#52694A'
        rate_ax.plot([year_number(t) for t in history],
                     [economy[t][key] for t in history],
                     color=rate_color, linestyle='-.', linewidth=1.7,
                     label='5-year mortgage rate')
        rate_ax.set_ylabel('Mortgage rate (%)', color=rate_color)
        rate_ax.tick_params(axis='y', colors=rate_color)
        rate_ax.yaxis.set_major_formatter(StrMethodFormatter('{x:.1f}%'))
        rate_ax.set_ylim(bottom=0)
        rate_ax.spines['right'].set_color(rate_color)
        lines, labels = [], []
        for axis in (ax, payment_ax, rate_ax):
            extra_lines, extra_labels = axis.get_legend_handles_labels()
            lines.extend(extra_lines)
            labels.extend(extra_labels)
        ax.legend(lines, labels, loc='upper left', fontsize=8)
        fig.set_size_inches(9.5, 4.8)
    else:
        ax.legend(loc='upper left', fontsize=8)
    show(fig)
    print('Same down payment percentage and amortization assumptions throughout. Excludes taxes, insurance and maintenance; no personal buying recommendation.')


# ------------------- Tkinter interface -------------------
# Each menu button opens a page. The math functions above remain independent
# of Tkinter, so they are easy to read and test separately.
NAMES = ['Introduction', 'Data Sources', 'Market Trends', 'Housing Comparison',
         'Economic Indicators', 'Time-Lag Analysis', 'Prediction & Affordability',
         'Conclusion']

class HousingApp:
    def __init__(self, root):
        self.root = root
        root.title('Ottawa Housing Market Analysis | Danica Wang')
        root.geometry('1120x800')
        root.minsize(760, 540)
        root.configure(bg=BEIGE)
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TCombobox', padding=5, fieldbackground=CREAM)
        header = tk.Frame(root, bg=BROWN, padx=20, pady=16)
        header.pack(fill='x')
        tk.Label(header, text='Ottawa Housing Market Analysis', font=('Arial', 22, 'bold'),
                 bg=BROWN, fg=CREAM).pack(anchor='w')
        tk.Label(header, text='Danica Wang  |  MTH1WE Independent Study Unit',
                 bg=BROWN, fg=CREAM, font=('Arial', 11)).pack(anchor='w')
        body = tk.Frame(root, bg=BEIGE)
        body.pack(fill='both', expand=True)
        self.menu = tk.Frame(body, bg='#EDE1D3', padx=10, pady=12)
        self.menu.pack(side='left', fill='y')
        self.buttons = []
        for i, name in enumerate(NAMES):
            button = tk.Button(self.menu, text=f'{i+1}. {name}', anchor='w',
                               relief='flat', borderwidth=0, highlightthickness=0,
                               padx=10, pady=10, width=25,
                               font=('Arial', 10), command=lambda n=i: self.open_page(n))
            button.pack(fill='x', pady=2)
            self.buttons.append(button)
        tk.Button(self.menu, text='Exit', command=root.destroy, bg=CREAM,
                  fg=BUTTON_TEXT, activebackground='#EDE1D3',
                  activeforeground=BUTTON_TEXT, relief='flat', borderwidth=0,
                  highlightthickness=0, pady=8).pack(fill='x', pady=12)
        self.right = tk.Frame(body, bg=BEIGE)
        self.right.pack(side='left', fill='both', expand=True)
        self.title = tk.Label(self.right, bg=BEIGE, fg=BROWN, font=('Arial', 19, 'bold'))
        self.title.pack(anchor='w', padx=18, pady=(14, 8))
        self.controls = tk.Frame(self.right, bg=BEIGE, padx=14)
        self.controls.pack(fill='x')
        # Scrollable content: long reports and multiple charts fit on one page.
        area = tk.Frame(self.right, bg=BEIGE)
        area.pack(fill='both', expand=True, padx=14, pady=10)
        self.canvas = tk.Canvas(area, bg=BEIGE, highlightthickness=0)
        scrollbar = ttk.Scrollbar(area, orient='vertical', command=self.canvas.yview)
        scrollbar.pack(side='right', fill='y')
        self.canvas.pack(side='left', fill='both', expand=True)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.content = tk.Frame(self.canvas, bg=BEIGE)
        self.window = self.canvas.create_window((0, 0), window=self.content, anchor='nw')
        self.content.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfigure(self.window, width=e.width))
        root.bind_all('<MouseWheel>', self.scroll)
        root.bind_all('<Button-4>', self.scroll)
        root.bind_all('<Button-5>', self.scroll)
        self.plot_widgets = []
        self.open_page(0)

    def scroll(self, event):
        # Do not intercept the wheel while editing a text box or using a dropdown.
        if isinstance(event.widget, ttk.Combobox):
            return
        if isinstance(event.widget, tk.Text) and str(event.widget.cget("state")) != "disabled":
            return
        if event.num == 4:
            amount = -1
        elif event.num == 5:
            amount = 1
        else:
            amount = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(amount, 'units')

    def clear(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def clear_results(self):
        self.clear(self.content)
        self.plot_widgets.clear()
        figures.clear()
        self.canvas.yview_moveto(0)

    def text(self, value):
        # Text widget keeps reports selectable and preserves the source Markdown.
        lines = value.splitlines() or ['']
        widget = tk.Text(self.content, wrap='word', bg=CREAM, fg=BROWN,
                         font=('Arial', 11), relief='flat', borderwidth=0,
                         highlightthickness=0, padx=14, pady=12,
                         height=max(4, sum(max(1, math.ceil(len(line)/85)) for line in lines)+3))
        widget.pack(fill='x', pady=(0, 10))
        widget.insert('1.0', value)
        widget.configure(state='disabled')
        return widget

    def markdown_text(self, parent, text, size=11, bold=False, background=CREAM):
        # A small Markdown reader for headings, bold text, code and links.
        widget = tk.Text(parent, wrap='word', bg=background, fg=BROWN,
                         font=('Arial', size, 'bold' if bold else 'normal'),
                         relief='flat', borderwidth=0, highlightthickness=0,
                         padx=6, pady=4, height=1, cursor='arrow')
        widget.tag_configure('bold', font=('Arial', size, 'bold'))
        widget.tag_configure('code', font=('Courier', size))
        pattern = r'(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?://[^)]+\))'
        for part in re.split(pattern, text):
            if part.startswith('**') and part.endswith('**'):
                widget.insert('end', part[2:-2], 'bold')
            elif part.startswith('`') and part.endswith('`'):
                widget.insert('end', part[1:-1], 'code')
            elif re.fullmatch(r'\[[^\]]+\]\(https?://[^)]+\)', part):
                label, url = part[1:-1].split('](', 1)
                tag = 'link' + str(widget.index('end-1c'))
                widget.tag_configure(tag, foreground='#52664A', underline=True)
                widget.tag_bind(tag, '<Button-1>', lambda e, u=url: webbrowser.open(u))
                widget.tag_bind(tag, '<Enter>', lambda e: widget.configure(cursor='hand2'))
                widget.tag_bind(tag, '<Leave>', lambda e: widget.configure(cursor='arrow'))
                widget.insert('end', label, tag)
            else:
                widget.insert('end', part)
        # Measure after Tkinter has assigned the actual display width.
        def resize(event=None):
            def fit():
                if not widget.winfo_exists():
                    return
                count = widget.count('1.0', 'end-1c', 'update', 'displaylines')
                height = max(1, (count if isinstance(count, int) else count[0] if count else 0) + 1)
                if int(widget.cget('height')) != height:
                    widget.configure(height=height)
            widget.after_idle(fit)
        widget.bind('<Configure>', resize)
        widget.configure(state='disabled')
        return widget

    def source_table(self, lines):
        rows = [[cell.strip() for cell in line.strip().strip('|').split('|')]
                for line in lines]
        rows = [row for row in rows if not all(re.fullmatch(r':?-+:?', cell) for cell in row)]
        if not rows:
            return
        frame = tk.Frame(self.content, bg='#D5C4B4')
        frame.pack(fill='x', pady=(4, 12))
        columns = len(rows[0])
        for c in range(columns):
            # Give longer text columns more room than numeric columns.
            longest = max(len(row[c].replace('**', '').replace('`', ''))
                          for row in rows if c < len(row))
            weight = max(1, min(5, (longest + 9) // 10))
            frame.grid_columnconfigure(c, weight=weight, uniform='source')
        for r, row in enumerate(rows):
            for c, cell in enumerate(row[:columns]):
                bg = '#EDE1D3' if r == 0 else (CREAM if r % 2 else '#F4E8DA')
                widget = self.markdown_text(frame, cell, size=11, bold=(r == 0), background=bg)
                if r == 0 or cell.startswith('**Total**'):
                    widget.configure(bg='#EDE1D3')
                widget.configure(width=1)
                widget.grid(row=r, column=c, sticky='nsew', padx=1, pady=1)

    def show_data_sources(self):
        self.clear_results()
        try:
            lines = data_sources().splitlines()
        except OSError as error:
            messagebox.showerror('Data sources', str(error))
            return
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith('|'):
                table = []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    table.append(lines[i])
                    i += 1
                self.source_table(table)
                continue
            if line:
                heading = re.match(r'^(#{1,6})\s+(.+)$', line)
                if heading:
                    level = len(heading.group(1))
                    widget = self.markdown_text(self.content, heading.group(2),
                                                size={1: 21, 2: 17, 3: 15, 4: 12}.get(level, 11), bold=True,
                                                background=BEIGE)
                    widget.pack(fill='x', pady=(16 if level <= 2 else 8, 4))
                else:
                    if line.startswith('- '):
                        line = '• ' + line[2:]
                    elif line.startswith('> '):
                        line = line[2:]
                    self.markdown_text(self.content, line).pack(fill='x', pady=(1, 3))
            i += 1
        # Live counts are separate from the information in the source document.
        self.markdown_text(self.content,
                           f'**CSV check:** {len(housing)} housing records, {len(economy)} economic records. '
                           f'Matching months: {len(housing.keys() & economy.keys())}.').pack(fill='x', pady=8)
        self.canvas.yview_moveto(0)

    def field(self, label, default, options=None, on_change=None):
        row = tk.Frame(self.controls, bg=BEIGE)
        row.pack(fill='x', pady=2)
        tk.Label(row, text=label, bg=BEIGE, fg=BROWN, width=26,
                 anchor='w').pack(side='left')
        value = tk.StringVar(value=str(default))
        if options is None:
            widget = tk.Entry(row, textvariable=value, bg=CREAM, fg=BROWN,
                              relief='flat', borderwidth=0, highlightthickness=0)
        else:
            widget = ttk.Combobox(row, textvariable=value, values=options, state='readonly')
        widget.pack(side='left', fill='x', expand=True)
        if options is not None and on_change is not None:
            widget.bind('<<ComboboxSelected>>', lambda event: on_change())
        return value

    def action(self, label, callback):
        tk.Button(self.controls, text=label, command=callback, bg=CREAM,
                  fg=BUTTON_TEXT, activebackground='#EDE1D3',
                  activeforeground=BUTTON_TEXT, relief='flat',
                  padx=14, pady=7).pack(anchor='w', pady=8)

    def run(self, function, *args):
        self.clear_results()
        output = StringIO()
        try:
            with redirect_stdout(output):
                function(*args)
            self.text(output.getvalue())
            for fig in figures:
                graph = FigureCanvasTkAgg(fig, master=self.content)
                graph.draw()
                graph.get_tk_widget().pack(fill='x', pady=(0, 14))
                self.plot_widgets.append(graph)
        except (ValueError, ZeroDivisionError, OSError) as error:
            messagebox.showerror('Unable to calculate', str(error))
        self.canvas.yview_moveto(0)

    def open_page(self, page):
        self.page = page
        self.title.configure(text=NAMES[page])
        for i, button in enumerate(self.buttons):
            button.configure(bg=MENU_SELECTED if i == page else '#EDE1D3',
                             fg=BUTTON_TEXT,
                             font=('Arial', 10, 'bold' if i == page else 'normal'),
                             activebackground=MENU_SELECTED if i == page else '#E3D3C4',
                             activeforeground=BUTTON_TEXT)
        self.clear(self.controls)
        # Hide the controls frame on pages without input fields.
        # An empty Tkinter frame can otherwise retain its previous height.
        self.controls.pack_forget()
        if page in (2, 3, 4, 5, 6):
            self.controls.pack(fill="x", after=self.title)
        self.clear_results()
        if page == 0:
            self.run(introduction)
        elif page == 1:
            self.show_data_sources()
        elif page in (2, 3, 4, 5, 6):
            self.house = self.field('Housing type', 'Composite', HOUSES, self.refresh_page if page in (2, 3, 4, 5) else None)
            if page == 2:
                self.action('Show market trends', lambda: self.run(market_trends, self.house.get()))
                self.run(market_trends, self.house.get())
            elif page == 3:
                self.action('Calculate statistics', lambda: self.run(housing_comparison, self.house.get()))
                self.run(housing_comparison, self.house.get())
            elif page == 4:
                self.action('Calculate correlation', self.show_correlation)
                self.show_correlation()
            elif page == 5:
                self.indicator = self.field('Economic indicator', '5YR MORTGAGE %', INDICATORS, self.refresh_page)
                self.action('Compare time delays', lambda: self.run(time_lag, self.house.get(), self.indicator.get()))
                self.run(time_lag, self.house.get(), self.indicator.get())
            else:
                self.model = self.field('Regression model', 'Linear', ['Linear', 'Exponential'])
                self.year = self.field('Prediction year', '2030')
                self.down = self.field('Down payment (%)', '20')
                rates = [row['5YR MORTGAGE %'] for row in economy.values() if '5YR MORTGAGE %' in row]
                self.rate = self.field('Mortgage rate (%)', rates[-1])
                self.years = self.field('Amortization (years)', '25', [15, 20, 25, 30])
                self.action('Calculate prediction and payment', self.show_prediction)
                self.show_prediction()
        elif page == 7:
            self.conclusion()

    def refresh_page(self):
        if self.page == 2:
            self.run(market_trends, self.house.get())
        elif self.page == 3:
            self.run(housing_comparison, self.house.get())
        elif self.page == 4:
            self.show_correlation()
        elif self.page == 5:
            self.run(time_lag, self.house.get(), self.indicator.get())

    def show_correlation(self):
        self.clear_results()
        ranking = economic_indicators(self.house.get())
        if not ranking:
            self.text('No valid correlations are available.')
            return
        rows = ['| Economic indicator | Correlation (r) | Valid months (n) |']
        for key, r, count in ranking:
            rows.append(f'| {key} | {r:+.3f} | {count} |')
        self.source_table(rows)
        self.markdown_text(self.content, '**My understanding**\n\n'
            '**r (correlation coefficient):** A number from -1 to +1 that tells me '
            'the strength and direction of a linear relationship. A positive r means '
            'the variables tend to increase together. A negative r means one tends '
            'to decrease as the other increases. Values closer to -1 or +1 show a '
            'stronger linear relationship, while values near zero show little or no '
            'linear relationship.\n\n'
            '**n (sample size):** The number of months with valid values for both '
            'the economic indicator and housing price. Missing values are excluded, '
            'so n can differ between indicators. For example, n = 106 means 106 '
            'matching monthly observations were used.').pack(fill='x', pady=(0, 10))
        self.markdown_text(self.content, '**My analysis**\n\n'
            f'{ranking[0][0]} has the strongest observed linear correlation '
            f'(r = {ranking[0][1]:+.3f}, n = {ranking[0][2]}). '
            'Correlation alone does not establish cause and effect.').pack(fill='x', pady=(0, 10))
        for fig in figures:
            graph = FigureCanvasTkAgg(fig, master=self.content)
            graph.draw()
            graph.get_tk_widget().pack(fill='x', pady=(0, 14))
            self.plot_widgets.append(graph)
        self.canvas.yview_moveto(0)

    def show_prediction(self):
        try:
            year = int(self.year.get())
            down = float(self.down.get())
            rate = float(self.rate.get())
            years = int(self.years.get())
            if not (2005 <= year <= 2035 and 20 <= down < 100 and 0 <= rate <= 20):
                raise ValueError
        except ValueError:
            messagebox.showerror('Invalid input', 'Use a year from 2005 to 2035, down payment from 20% to below 100%, and mortgage rate from 0% to 20%.')
            return
        self.run(prediction, self.house.get(), self.model.get(), year, down, rate, years)

    def conclusion(self):
        data = prices('Composite')
        first, last = min(data), max(data)
        growth = (data[last] / data[first] - 1) * 100
        types = [name for name in HOUSES if name != 'Composite']
        latest = {name: list(prices(name).values())[-1] for name in types}
        spreads = {}
        for name in types:
            q1, _, q3 = stats.quantiles(list(prices(name).values()), n=4, method='inclusive')
            spreads[name] = q3 - q1
        cheapest = min(latest, key=latest.get)
        stable = min(spreads, key=spreads.get)
        ranking = []
        for key in INDICATORS:
            x, y = paired(data, key)
            r = correlation(x, y)
            if r is not None:
                ranking.append((key, r, len(x)))
        ranking.sort(key=lambda row: abs(row[1]), reverse=True)
        top_three = ranking[:3]
        top_summary = '; '.join(f'{key} (r = {r:+.3f}, n = {n})' for key, r, n in top_three)
        rate_key = '5YR MORTGAGE %'
        price_changes = {t: (data[t]/data[t-1]-1)*100 for t in data if t-1 in data}
        lag_answers = []
        # Test the same five delays for each of the three leading indicators.
        for key, _, _ in top_three:
            changes = {t: economy[t][key] - economy[t-1][key]
                       for t in economy if t-1 in economy and key in economy[t]
                       and key in economy[t-1]}
            delays = []
            for lag in [0, 3, 6, 9, 12]:
                pairs = [(v, price_changes[t+lag]) for t, v in changes.items()
                         if t+lag in price_changes and t in data and t-1 in data]
                coefficient = correlation([p[0] for p in pairs], [p[1] for p in pairs])
                if coefficient is not None:
                    delays.append((lag, coefficient, len(pairs)))
            if delays:
                lag, r, n = max(delays, key=lambda item: abs(item[1]))
                lag_answers.append(f'{key}: {lag} months (r = {r:+.3f}, n = {n})')
        lag_summary = '; '.join(lag_answers)
        x = [(t-first)/12 for t in data]
        y = list(data.values())
        m, b = regression(x, y)
        em, eb = regression(x, [math.log(v) for v in y])
        target = (2030*12-first)/12
        linear = m*target+b
        exponential = math.exp(em*target+eb)
        payments = {t: mortgage(data[t], economy[t][rate_key], 20, 25)
                    for t in data if t in economy and rate_key in economy[t]}
        low = min(payments, key=payments.get)
        recent = max(payments)
        answers = [
            f'The composite benchmark price rose from {money(data[first])} in {date_label(first)} to {money(data[last])} in {date_label(last)}, an increase of {growth:.2f}%.',
            f'{cheapest.replace("_", " ")} has the lowest latest benchmark price ({money(latest[cheapest])}). {stable.replace("_", " ")} has the smallest historical dollar IQR ({money(spreads[stable])}), meaning the middle half of its recorded prices had the smallest dollar spread.',
            f'The three strongest observed correlations with composite prices are {top_summary}. These describe relationships, not proof of cause.',
            f'For the three leading indicators from Question 3, the strongest tested delays are: {lag_summary}. I compared monthly indicator changes with later monthly percentage price changes at 0, 3, 6, 9 and 12 months.',
            f'For January 2030, the linear model estimates {money(linear)} and the exponential model estimates {money(exponential)}. These are extrapolations based on past trends, not guaranteed future prices.',
            f'With a 20% down payment and 25-year amortization, the lowest estimated monthly mortgage payment in the matched data was {money(payments[low])} in {date_label(low)}. The estimate in {date_label(recent)} was {money(payments[recent])}. Taxes, insurance and maintenance are excluded.'
        ]
        for i, (question, answer) in enumerate(zip(QUESTIONS, answers), 1):
            card = tk.Frame(self.content, bg=CREAM, padx=14, pady=12)
            card.pack(fill='x', pady=(0, 10))
            tk.Label(card, text=f'{i}. {question}', bg=CREAM, fg=BROWN,
                     wraplength=550, justify='left', font=('Arial', 12, 'bold')).pack(anchor='w')
            tk.Label(card, text=answer, bg=CREAM, fg=BROWN,
                     wraplength=550, justify='left', font=('Arial', 11)).pack(anchor='w', pady=(7, 0))
        tk.Label(self.content, text='These answers use the supplied historical data, not live market prices.',
                 bg=BEIGE, fg=BROWN, wraplength=550, justify='left').pack(anchor='w', pady=8)


def main():
    root = tk.Tk()
    HousingApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
