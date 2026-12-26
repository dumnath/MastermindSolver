def format_number(number, decimal):
    if number == int(number):
        return str(int(number))
    return f"{number:.{decimal}f}"