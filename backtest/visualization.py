import matplotlib.pyplot as plt
import numpy as np


def plot_equity_curve(equity_curve):

    plt.figure(figsize=(10,5))
    plt.plot(equity_curve)

    plt.title("Equity Curve")
    plt.xlabel("Trades")
    plt.ylabel("Capital")

    plt.grid(True)
    plt.show()


def plot_drawdown(equity_curve):

    equity = np.array(equity_curve)

    peak = np.maximum.accumulate(equity)
    drawdown = (equity - peak) / peak

    plt.figure(figsize=(10,5))
    plt.plot(drawdown)

    plt.title("Drawdown Curve")
    plt.xlabel("Trades")
    plt.ylabel("Drawdown")

    plt.grid(True)
    plt.show()