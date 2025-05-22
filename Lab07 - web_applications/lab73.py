import requests
from flask import Flask, request
import csv

def getStock(symbol):
    baseURL = 'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&datatype=csv'
    keyPart = '&apikey=' + ""  # Add API key
    symbolPart = '&symbol=' + symbol
    stockResponse = requests.get(baseURL + keyPart + symbolPart)
    return stockResponse.text  # Return only text part of response

    # stock_data = getStock('MSFT')  # Replace 'AAPL' with the desired stock symbol
    # print(stock_data)

app = Flask(__name__)
app.debug = True


@app.route('/')
def form_example():
    html = ''
    html += '\n<html>\n'
    html += '<body>\n'
    html += '<form method="POST" action="form_input">\n'
    html += 'stock symbol: <input type="text" name="stock_symbol" />\n'
    html += '<input type="checkbox" id="opening_price" name="opening_price" value="op"\n>'
    html += '<label for="opening_price"> the opening price is </label><br>\n'
    html += '<input tyoe = "checkbox" id="high_price" name="high_price" value = "hp"'
    hmtl += '<label for= "high_price"> the high price is </label><br>'
    html += '<input type="checkbox" id="low_price" name="low_price" value="lp">\n'
    html += '<label for="low_priceo"> the low price is </label><br>\n'
    html += '<input type="checkbox" id="current_price" name="current_price" value="cp"\n>'
    html += '<label for="current_price"> the current price is </label><br><br>\n'
    html += '<input type="submit" value="Submit">\n'
    html += '</form>\n'
    html += '</body>\n'
    html += '</html>\n'
    return html


@app.route('/form_input', methods=['POST'])
def form_input():
    stock_symbol = request.form['stock_symbol']
    opening_price = str(request.form.getlist('opening_price'))
    high_price = str(request.form.getlist('high_price'))
    low_price = str(request.form.getlist('low_price'))
    current_price = str(request.form.getlist('current_price'))
    stock_symbol = stock_symbol.upper()
    stockString = getStock(stock_symbol)
    html = ''
    html += '<html>'    
    html += '<title>;)</title>'
    html += '<body bgcolor="lightgrey">'
    if stockString != '{}':
        stockList = stockString.split(',')
        html += '<h2> The value for ' + userInput + ' is as follows: </h2>'
        if opening_price == '[\'op\']':
            html += '<p>Opening Price: ' + stockList[10] + '</p>'
        if high_price == '[\'hp\']':
            html += '<p>High: ' + stockList[11] + '</p>'
        if low_price == '[\'lp\']':
            html += '<p>Low: ' + stockList[12] + '</p>'
        if current_price == '[\'cp\']':
            html += '<p>Current Price: ' + stockList[13] + '</p>'
    else:
        html += '<p> ERROR! PLEASE ENTER VALID SYMBOL! </p>'
    html += '<a href="http://127.0.0.1:5000">Back</a>'
    html += '</body>'
    html += '</html>'
    return html


if __name__ == '__main__':
    app.run()

# <html>
# <body>

# <h2>Checkboxes</h2>
# <p>The <strong>input type="checkbox"</strong> defines a checkbox:</p>

# <form action="/action_page.php">
#   <input type="checkbox" id="opening_price" name="opening_price" value="op">
#   <label for="vehicle1"> the opening price is </label><br>
#   <input type="checkbox" id="low_price" name="low_price" value="lp">
#   <label for="vehicle2"> the low price is </label><br>
#   <input type="checkbox" id="vehicle3" name="vehicle3" value="Boat">    
#   <label for="vehicle3"> the current price is </label><br><br>
#   <input type="submit" value="Submit">
# </form> 

# </body>
# </html>

# @app.route('/form_input', methods=['POST'])
# def form_input():
#     stock_symbol = request.form['stock_symbol']
#     stock_data = getStock(stock_symbol)
#     # if len(stock_symbol)<2 or "Thank you":
#     #     error_message = 'Invalid stock symbol. Please enter a valid symbol.'
#     #     return '<html><body>' + the given stock symbol does not exist + '<p><a href=http://127.0.0.1:5000>Back</a></body></html>'

#     stock_data = csv.DictReader(stock_data.splitlines())
#     stock = next(stock_data)  # Assuming there is only one row in the CSV response

#     html = ''
#     html += '\n<html>\n'
#     html += '<body>\n'
#     html += 'the stock symbol you have entered is: ' + stock_symbol + '\n'
#     html += '<p>'
#     html += '\n' + 'The opening price: ' + str(stock['open']) + '\n'
#     html += '<p>'
#     html += 'The low price: ' + str(stock['low']) + '\n'
#     html += '<p>'
#     html += 'The current price: ' + str(stock['price']) + '\n'
#     html += '<a href=http://127.0.0.1:5000"> click to go Back</a>'
#     html += '</body>\n'
#     html += '</html>\n'
#     return html
