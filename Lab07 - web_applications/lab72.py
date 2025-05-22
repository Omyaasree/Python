import requests 

def getStock(MSFT):
    baseURL = 'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&datatype=csv'
    keyPart = '&apikey=' + "XLUKKY7GEV5W7090" #Add API key
    symbolPart = '&symbol=' + symbol
    stockResponse = requests.get(baseURL+keyPart+symbolPart)
    return stockResponse.text  #Return only text part of response