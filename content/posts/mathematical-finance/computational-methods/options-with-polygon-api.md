---
title: "Options with Polygon API"
---

# Options with Polygon API

*These examples use the Polygon API and market data as they were in 2023.*

GitHub repository for this project: [option.py](https://github.com/emre-ozer/mathematical-finance/blob/main/polygon-options/option.py)

### Table of contents

- [What is polygon.io?](#what-is-polygon.io)

- [Roadmap](#roadmap)

- [Determining inputs](#determining-inputs)

- [Computing the implied volatility](#computing-the-implied-volatility)

- [Greeks](#greeks)

- [Output and a test run](#output-and-a-test-run)

## What is polygon.io?

[polygon.io](https://polygon.io) provides APIs for various financial markets including stock, option, index, forex and crypto. For this project, we will need option market data (as well as data about the underlyings). I use the free version, which has feature and data limitations. I also use Python 3.11 throughout.

[Option snapshot](https://polygon.io/docs/options/get_v3_snapshot_options__underlyingasset___optioncontract) is a paid feature of the polygon option API. Basically, it provides all information about an options contract: current price, time to expiry, break even price, implied volatility, Greeks and so on. The aim of this mini-project is to implement this from scratch.

For reference, here is the documentation I have referred to: [Polygon Python documentation](https://polygon.readthedocs.io/en/latest/index.html)

## Roadmap

Here is a rough outline of the roadmap I followed for the implementation:

1.  Determine inputs: risk-free rate $r$, dividend rate of underlying $d$, spot price $S$, time of expiry $T$, strike $K$.

2.  Compute the implied volatility.

3.  Compute Greeks.

4.  Clean up code and organise in an option class (OOP).

Before we get started, we need to initialize the Python clients for three polygon APIs: options, stocks, and reference. This is done through:

```python
import polygon
reference_client = polygon.ReferenceClient(client_ID)
stocks_client = polygon.StocksClient(client_ID)
options_client = polygon.OptionsClient(client_ID)
```

## Determining inputs

-   **Risk-free interest rate:** for this, I use the risk-free one-year treasury rate. Note that this rate (yield) changes every day. At the time of writing it was around 5%. As polygon API does not provide this rate, I have fixed it in code manually. Clearly, there is room for improvement in how I have handled this.

-   **Spot:** the free version of polygon stocks API doesn't provide information about the current date, the latest is the previous day. To get the price information on the previous day, one can use the `get_previous_close` function of the stocks API. This provides opening, closing, high, low and volume weighted prices for the previous trading day.

    I don't know whether the closing price or the volume weighted price is better to use, I chose volume weighted. One only needs the ticker of the underlying (e.g. AAPL, META etc.) as an input.

    ```python
    S = stock_client.get_previous_close(ticker).get("results")[0].get("vw")
    ```

-   **Dividend rate:** polygon reference API provides past dividend payments through the `get_stock_dividends` function. However, the free account is limited to 5 queries per minute - so it doesn't make sense to access all previous dividend payments.

    Hence, I will approximate the dividend rate using a single query: the latest dividend payment. We simply get the latest dividend payment and the payment frequency (number of payments in a year) using the `get_stock_dividends` function. Note that if the stock pays no dividends (e.g. META), this function returns a null object and one needs to check for this case.

    The dividend rate is approximated as the latest dividend payment times the frequency, divided by the current stock price.

-   **Time to expiry:** it is best to use datetime objects for this. One enters the expiry date for the option, and the previous day’s date. Then, the following code block counts the time to expiry in units of years:

    ```python
    import datetime as dt
    expiry = dt.date(2023,8,18)
    previous = dt.date.today() - dt.timedelta(days=1)
    T = (expiry - previous).days / 365
    ```

-   **Strike:** this is a user input, determined by the particular option contract one is interested in.

## Computing the implied volatility

This is simple, one just needs to fetch the market price of the option and solve for $\sigma$ for which it matches the Black-Scholes price. The market price on the previous day is fetched by

```python
options_client.get_previous_close(opt_ticker)
```

Again, I am using the volume weighted price, but can also consider the closing price. To solve for $\sigma$, I use `scipy.fsolve`. To illustrate how this works, consider a call option. `fsolve` finds the value at which a function equals zero, and so we write a function that outputs the difference between the Black-Scholes price and the market price of an options contract:

```python
def __BS_call(self, vol):
    S = self.spot
    K = self.strike
    r = self.r
    d = self.d
    T = self.T
    a1 = (log(S/K) + (r - d + 0.5*vol*vol)*T) / (vol*sqrt(T))
    a2 = (log(S/K) + (r - d - 0.5*vol*vol)*T) / (vol*sqrt(T))
    return exp(-d*T)*S*self.__phi(a1) - K*exp(-r*T)*self.__phi(a2) - self.market_price
```

Note that this is a function of an option class, all inputs to the Black-Scholes formula are attributes of an instance of this class - except for the volatility which we solve for.

As a side note, the function `__phi(x)` here is the cumulative normal function, and is easily implemented in terms of the error function:

```python
def __phi(self, x):
    return (1.0 + erf(x / sqrt(2.0))) / 2.0
```

## Greeks

Once we have solved for the implied volatility, we simply evaluate the analytic expressions for the Greeks. See [Vanilla Greeks](/posts/mathematical-finance/theory/vanilla-greeks) on the subject for a list of the analytic expressions. To illustrate, the delta is computed by the function:

```python
def __Delta(self):
    S = self.spot
    K = self.strike
    r = self.r
    d = self.d
    T = self.T
    vol = self.implied_vol
    a1 = (log(S/K) + (r - d + 0.5*vol*vol)*T) / (vol*sqrt(T))
    a2 = (log(S/K) + (r - d - 0.5*vol*vol)*T) / (vol*sqrt(T))
    if self.type == 'C':
        return exp(-d*T)*self.__phi(a1) + (exp(-d*T)*S*exp(-a1*a1/2) - exp(-r*T)*K*exp(-a2*a2/2)) / (S*vol*sqrt(2*pi*T))
    else:
        return exp(-d*T)*self.__phi(a1) + (exp(-d*T)*S*exp(-a1*a1/2) - exp(-r*T)*K*exp(-a2*a2/2)) / (S*vol*sqrt(2*pi*T)) - exp(-d*T)
```

where the type variable equals `'C'` for a call, and `'P'` for a put.

## Output and a test run

I have structured the output similar to the polygon's snapshot function, it returns a set of dictionaries:

```python
def snapshot(self):
    details = {"contract_type": 'call' if self.type == 'C' else 'put',
                "exercise_style": self.exercise_style,
                "expiration_date": self.expiry_date.strftime('%Y-%m-%d'),
                "strike_price": self.strike,
                "ticker": self.ticker}
    greeks = {"delta": self.__Delta(),
                "gamma": self.__Gamma(),
                "vega": self.__Vega(),
                "rho": self.__Rho(),
                "theta": self.__Theta()}
    return {"details": details,
            "implied_volatility": self.implied_vol,
                "greeks" : greeks }
```

The exercise style of the option is accessed through:

```python
self.exercise_style = reference_client.get_option_contract(self.ticker).get('results').get('exercise_style')
```

As an example case, consider a call option struck at 200 for AAPL, expiring on 2023-08-18. When we run the code

```python
opt1 = Option('AAPL', 200, 'C', dt.date(2023,8,18))
print(opt1.snapshot())
```

we get the output (at the time of writing 2023-06-20)

```text
{'details': {'contract_type': 'call',
    'exercise_style': 'american',
    'expiration_date': '2023-08-18',
    'strike_price': 200,
    'ticker': 'AAPL230818C00200000'},
'implied_volatility': 0.19197814859347587,
'greeks': {'delta': 0.2025270778382304,
    'gamma': 0.019533409530053225,
    'vega': 21.20358805737834,
    'rho': 5.9148925438389846,
    'theta': -14.05094136288048}}
```
