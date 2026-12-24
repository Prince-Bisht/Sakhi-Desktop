import pyautogui


def map_coordinates(x, y):

    if type(x) is not int or type(y) is not int:
        raise ValueError(
            "Coordinates must be integers."
        )

    if not (0 <= x <= 1000 and 0 <= y <= 1000):
        raise ValueError(
            "Invalid normalized coordinates."
        )

    width, height = pyautogui.size()

    return {
        "x": round(x * (width - 1) / 1000),
        "y": round(y * (height - 1) / 1000)
    }